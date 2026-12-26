import os
import sqlite3


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "shoe_store.db")
IMAGES_DIR = os.path.join(BASE_DIR, "static", "images")
PLACEHOLDER_IMAGE = "images/picture.png"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def authenticate_user(login, password):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT u.user_id, u.full_name, u.login, r.role_name
            FROM users u
            JOIN roles r ON r.role_id = u.role_id
            WHERE u.login = ? AND u.password = ?
            """,
            (login.strip(), password),
        ).fetchone()
    if row is None:
        return None
    return dict(row)


def get_lookups():
    with get_connection() as conn:
        categories = [
            dict(r)
            for r in conn.execute(
                "SELECT category_id, category_name FROM categories ORDER BY category_name"
            ).fetchall()
        ]
        manufacturers = [
            dict(r)
            for r in conn.execute(
                "SELECT manufacturer_id, manufacturer_name FROM manufacturers ORDER BY manufacturer_name"
            ).fetchall()
        ]
        suppliers = [
            dict(r)
            for r in conn.execute(
                "SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name"
            ).fetchall()
        ]
        units = [
            dict(r)
            for r in conn.execute(
                "SELECT unit_id, unit_name FROM units ORDER BY unit_name"
            ).fetchall()
        ]
    return {
        "categories": categories,
        "manufacturers": manufacturers,
        "suppliers": suppliers,
        "units": units,
    }


def list_products(search_query="", supplier_id=None, sort_stock=""):
    sql = """
        SELECT
            p.product_id,
            p.article,
            p.product_name,
            p.price,
            p.discount,
            p.stock_quantity,
            p.description,
            p.photo_path,
            p.category_id,
            c.category_name,
            p.manufacturer_id,
            m.manufacturer_name,
            p.supplier_id,
            s.supplier_name,
            p.unit_id,
            u.unit_name
        FROM products p
        JOIN categories c ON c.category_id = p.category_id
        JOIN manufacturers m ON m.manufacturer_id = p.manufacturer_id
        JOIN suppliers s ON s.supplier_id = p.supplier_id
        JOIN units u ON u.unit_id = p.unit_id
        WHERE 1 = 1
    """
    params = []

    if supplier_id not in (None, "", "all"):
        sql += " AND p.supplier_id = ?"
        params.append(int(supplier_id))

    if sort_stock == "asc":
        sql += " ORDER BY p.stock_quantity ASC, p.product_id ASC"
    elif sort_stock == "desc":
        sql += " ORDER BY p.stock_quantity DESC, p.product_id ASC"
    else:
        sql += " ORDER BY p.product_id ASC"

    with get_connection() as conn:
        rows = [dict(r) for r in conn.execute(sql, params).fetchall()]

    # Поиск по всем текстовым полям на Python для корректного регистронезависимого сравнения кириллицы
    needle = (search_query or "").strip().lower()
    if needle:
        filtered = []
        for item in rows:
            haystack = " ".join(
                [
                    str(item["article"] or ""),
                    str(item["product_name"] or ""),
                    str(item["description"] or ""),
                    str(item["category_name"] or ""),
                    str(item["manufacturer_name"] or ""),
                    str(item["supplier_name"] or ""),
                    str(item["unit_name"] or ""),
                ]
            ).lower()
            if needle in haystack:
                filtered.append(item)
        rows = filtered

    for item in rows:
        price = float(item["price"])
        discount = float(item["discount"])
        item["final_price"] = round(price * (1.0 - discount / 100.0), 2)
        item["display_photo"] = _resolve_photo_url(item["photo_path"])

    return rows


def get_product_by_id(product_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                p.product_id,
                p.article,
                p.product_name,
                p.price,
                p.discount,
                p.stock_quantity,
                p.description,
                p.photo_path,
                p.category_id,
                c.category_name,
                p.manufacturer_id,
                m.manufacturer_name,
                p.supplier_id,
                s.supplier_name,
                p.unit_id,
                u.unit_name
            FROM products p
            JOIN categories c ON c.category_id = p.category_id
            JOIN manufacturers m ON m.manufacturer_id = p.manufacturer_id
            JOIN suppliers s ON s.supplier_id = p.supplier_id
            JOIN units u ON u.unit_id = p.unit_id
            WHERE p.product_id = ?
            """,
            (int(product_id),),
        ).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["display_photo"] = _resolve_photo_url(item["photo_path"])
    return item


def _resolve_photo_url(photo_path):
    if not photo_path:
        return f"/static/{PLACEHOLDER_IMAGE}"
    full_path = os.path.join(BASE_DIR, "static", photo_path)
    if os.path.isfile(full_path):
        return f"/static/{photo_path}"
    return f"/static/{PLACEHOLDER_IMAGE}"


def _safe_delete_image(conn, old_photo_path, exclude_product_id=None):
    """Удаляет старый файл изображения с диска, если это не заглушка и он не используется другими товарами."""
    if not old_photo_path or old_photo_path == PLACEHOLDER_IMAGE:
        return
    if exclude_product_id is not None:
        count = conn.execute(
            "SELECT COUNT(*) FROM products WHERE photo_path = ? AND product_id != ?",
            (old_photo_path, int(exclude_product_id)),
        ).fetchone()[0]
    else:
        count = conn.execute(
            "SELECT COUNT(*) FROM products WHERE photo_path = ?",
            (old_photo_path,),
        ).fetchone()[0]
    if count > 0:
        return
    full_path = os.path.join(BASE_DIR, "static", old_photo_path)
    if os.path.isfile(full_path):
        os.remove(full_path)


def create_product(data):
    with get_connection() as conn:
        max_id = conn.execute("SELECT COALESCE(MAX(product_id), 0) FROM products").fetchone()[0]
        next_id = int(max_id) + 1
        conn.execute(
            """
            INSERT INTO products (
                product_id, article, product_name, unit_id, price,
                supplier_id, manufacturer_id, category_id, discount,
                stock_quantity, description, photo_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                next_id,
                data["article"],
                data["product_name"],
                int(data["unit_id"]),
                float(data["price"]),
                int(data["supplier_id"]),
                int(data["manufacturer_id"]),
                int(data["category_id"]),
                float(data["discount"]),
                int(data["stock_quantity"]),
                data["description"],
                data.get("photo_path"),
            ),
        )
        conn.commit()
    return get_product_by_id(next_id)


def update_product(product_id, data):
    pid = int(product_id)
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT photo_path FROM products WHERE product_id = ?",
            (pid,),
        ).fetchone()
        if existing is None:
            raise ValueError("Товар не найден в базе данных.")
        old_photo = existing["photo_path"]
        new_photo = data.get("photo_path", old_photo)

        conn.execute(
            """
            UPDATE products
            SET
                article = ?,
                product_name = ?,
                unit_id = ?,
                price = ?,
                supplier_id = ?,
                manufacturer_id = ?,
                category_id = ?,
                discount = ?,
                stock_quantity = ?,
                description = ?,
                photo_path = ?
            WHERE product_id = ?
            """,
            (
                data["article"],
                data["product_name"],
                int(data["unit_id"]),
                float(data["price"]),
                int(data["supplier_id"]),
                int(data["manufacturer_id"]),
                int(data["category_id"]),
                float(data["discount"]),
                int(data["stock_quantity"]),
                data["description"],
                new_photo,
                pid,
            ),
        )
        conn.commit()
        if old_photo and new_photo != old_photo:
            _safe_delete_image(conn, old_photo, exclude_product_id=pid)
    return get_product_by_id(pid)


def delete_product(product_id):
    pid = int(product_id)
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT product_name, photo_path FROM products WHERE product_id = ?",
            (pid,),
        ).fetchone()
        if existing is None:
            raise ValueError("Товар не найден в базе данных.")

        in_orders = conn.execute(
            "SELECT COUNT(*) FROM order_items WHERE product_id = ?",
            (pid,),
        ).fetchone()[0]
        if in_orders > 0:
            raise PermissionError(
                "Удаление невозможно: выбранный товар присутствует в одном или нескольких заказах. "
                "Удалите или измените связанные заказы, либо обнулите остаток товара на складе."
            )

        old_photo = existing["photo_path"]
        conn.execute("DELETE FROM products WHERE product_id = ?", (pid,))
        conn.commit()
        if old_photo:
            _safe_delete_image(conn, old_photo)
    return True
