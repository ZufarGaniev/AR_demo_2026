import datetime
import os
import sqlite3
import sys

import openpyxl


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "shoe_store.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")
DUMP_PATH = os.path.join(BASE_DIR, "database", "schema_and_data.sql")


def clean_str(value):
    if value is None:
        return ""
    return str(value).replace("\xa0", " ").strip()


def parse_date(value):
    """Преобразование даты из Excel; исправление некорректной даты '30.02.2025' -> '2025-02-28'."""
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.strftime("%Y-%m-%d")
    text = clean_str(value)
    if text == "30.02.2025":
        return "2025-02-28"
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.datetime.strptime(text, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Не удалось распознать дату: {value!r}")


def get_or_create_lookup(cursor, table_name, id_col, name_col, value):
    cleaned = clean_str(value)
    cursor.execute(
        f"SELECT {id_col} FROM {table_name} WHERE {name_col} = ?",
        (cleaned,),
    )
    row = cursor.fetchone()
    if row is not None:
        return row[0]
    cursor.execute(
        f"INSERT INTO {table_name} ({name_col}) VALUES (?)",
        (cleaned,),
    )
    return cursor.lastrowid


def import_all(import_dir):
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
        cursor.executescript(schema_file.read())

    # 1. Импорт пользователей и ролей
    users_wb = openpyxl.load_workbook(
        os.path.join(import_dir, "user_import.xlsx"),
        data_only=True,
    )
    users_ws = users_wb.active
    for row_idx in range(2, users_ws.max_row + 1):
        role_name = clean_str(users_ws.cell(row_idx, 1).value)
        full_name = clean_str(users_ws.cell(row_idx, 2).value)
        login = clean_str(users_ws.cell(row_idx, 3).value)
        password = clean_str(users_ws.cell(row_idx, 4).value)
        if not login:
            continue
        role_id = get_or_create_lookup(cursor, "roles", "role_id", "role_name", role_name)
        cursor.execute(
            "INSERT INTO users (role_id, full_name, login, password) VALUES (?, ?, ?, ?)",
            (role_id, full_name, login, password),
        )

    # 2. Импорт пунктов выдачи (индекс строки = ID пункта выдачи в Заказ_import.xlsx)
    pvz_wb = openpyxl.load_workbook(
        os.path.join(import_dir, "Пункты выдачи_import.xlsx"),
        data_only=True,
    )
    pvz_ws = pvz_wb.active
    for row_idx in range(1, pvz_ws.max_row + 1):
        address = clean_str(pvz_ws.cell(row_idx, 1).value)
        if not address:
            continue
        cursor.execute(
            "INSERT INTO pickup_points (pickup_point_id, address) VALUES (?, ?)",
            (row_idx, address),
        )

    # 3. Импорт товаров и справочников (категории, производители, поставщики, ед. изм.)
    tovar_wb = openpyxl.load_workbook(
        os.path.join(import_dir, "Tovar.xlsx"),
        data_only=True,
    )
    tovar_ws = tovar_wb.active
    article_to_id = {}
    for row_idx in range(2, tovar_ws.max_row + 1):
        article = clean_str(tovar_ws.cell(row_idx, 1).value)
        if not article:
            continue
        product_name = clean_str(tovar_ws.cell(row_idx, 2).value)
        unit_name = clean_str(tovar_ws.cell(row_idx, 3).value)
        price = float(tovar_ws.cell(row_idx, 4).value or 0)
        supplier_name = clean_str(tovar_ws.cell(row_idx, 5).value)
        manufacturer_name = clean_str(tovar_ws.cell(row_idx, 6).value)
        category_name = clean_str(tovar_ws.cell(row_idx, 7).value)
        discount = float(tovar_ws.cell(row_idx, 8).value or 0)
        stock_quantity = int(tovar_ws.cell(row_idx, 9).value or 0)
        description = clean_str(tovar_ws.cell(row_idx, 10).value)
        photo_raw = clean_str(tovar_ws.cell(row_idx, 11).value)
        photo_path = f"images/{photo_raw}" if photo_raw else None

        unit_id = get_or_create_lookup(cursor, "units", "unit_id", "unit_name", unit_name)
        supplier_id = get_or_create_lookup(cursor, "suppliers", "supplier_id", "supplier_name", supplier_name)
        manufacturer_id = get_or_create_lookup(
            cursor,
            "manufacturers",
            "manufacturer_id",
            "manufacturer_name",
            manufacturer_name,
        )
        category_id = get_or_create_lookup(cursor, "categories", "category_id", "category_name", category_name)

        cursor.execute(
            """
            INSERT INTO products (
                article, product_name, unit_id, price, supplier_id,
                manufacturer_id, category_id, discount, stock_quantity,
                description, photo_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                article,
                product_name,
                unit_id,
                price,
                supplier_id,
                manufacturer_id,
                category_id,
                discount,
                stock_quantity,
                description,
                photo_path,
            ),
        )
        article_to_id[article] = cursor.lastrowid

    # 4. Импорт заказов и позиций заказов (нормализация пар "Артикул, Количество")
    orders_wb = openpyxl.load_workbook(
        os.path.join(import_dir, "Заказ_import.xlsx"),
        data_only=True,
    )
    orders_ws = orders_wb.active
    for row_idx in range(2, orders_ws.max_row + 1):
        order_id_val = orders_ws.cell(row_idx, 1).value
        if order_id_val is None:
            continue
        order_id = int(order_id_val)
        items_str = clean_str(orders_ws.cell(row_idx, 2).value)
        order_date = parse_date(orders_ws.cell(row_idx, 3).value)
        delivery_date = parse_date(orders_ws.cell(row_idx, 4).value)
        pickup_point_id = int(orders_ws.cell(row_idx, 5).value)
        client_full_name = clean_str(orders_ws.cell(row_idx, 6).value)
        pickup_code = int(orders_ws.cell(row_idx, 7).value)
        status_name = clean_str(orders_ws.cell(row_idx, 8).value)

        cursor.execute(
            "SELECT user_id FROM users WHERE full_name = ? ORDER BY user_id ASC LIMIT 1",
            (client_full_name,),
        )
        user_row = cursor.fetchone()
        if user_row is None:
            raise ValueError(f"Пользователь не найден в БД: {client_full_name}")
        user_id = user_row[0]

        status_id = get_or_create_lookup(
            cursor,
            "order_statuses",
            "status_id",
            "status_name",
            status_name,
        )

        cursor.execute(
            """
            INSERT INTO orders (
                order_id, order_date, delivery_date, pickup_point_id,
                user_id, pickup_code, status_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (order_id, order_date, delivery_date, pickup_point_id, user_id, pickup_code, status_id),
        )

        # Разбор строки вида "А112Т4, 2, F635R4, 2" на нормализованные позиции order_items
        tokens = [token.strip() for token in items_str.split(",") if token.strip()]
        for idx in range(0, len(tokens), 2):
            item_article = tokens[idx]
            item_qty = int(tokens[idx + 1])
            if item_article not in article_to_id:
                raise ValueError(f"Артикул {item_article!r} из заказа {order_id} отсутствует в Tovar.xlsx")
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                (order_id, article_to_id[item_article], item_qty),
            )

    conn.commit()

    # Проверка целостности внешних ключей
    cursor.execute("PRAGMA foreign_key_check")
    fk_errors = cursor.fetchall()
    if fk_errors:
        raise RuntimeError(f"Нарушение ссылочной целостности: {fk_errors}")

    # Сохранение полного SQL-скрипта БД (структура + данные)
    with open(DUMP_PATH, "w", encoding="utf-8") as dump_file:
        dump_file.write("PRAGMA foreign_keys = ON;\n")
        for line in conn.iterdump():
            dump_file.write(f"{line}\n")

    # Вывод статистики
    for table in (
        "roles",
        "users",
        "categories",
        "manufacturers",
        "suppliers",
        "units",
        "products",
        "pickup_points",
        "order_statuses",
        "orders",
        "order_items",
    ):
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table}: {count}")

    conn.close()
    print(f"БД успешно создана: {DB_PATH}")
    print(f"SQL-дамп сохранён: {DUMP_PATH}")


if __name__ == "__main__":
    source_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "import_data")
    import_all(source_dir)
