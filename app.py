import base64
import io
import json
import mimetypes
import os
import secrets
import sqlite3
import threading
import time
import urllib.parse
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import db_service

try:
    from PIL import Image
except ImportError:
    Image = None


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
IMAGES_DIR = os.path.join(STATIC_DIR, "images")

MAX_PHOTO_WIDTH = 300
MAX_PHOTO_HEIGHT = 200
EDIT_LOCK_TTL_SECONDS = 300

SESSIONS = {}
EDIT_LOCK = {"token": None, "product_id": None, "updated_at": 0.0}
STATE_MUTEX = threading.Lock()


def validate_product_payload(payload):
    errors = []
    article = str(payload.get("article", "")).strip()
    product_name = str(payload.get("product_name", "")).strip()
    description = str(payload.get("description", "")).strip()

    if not article:
        errors.append("Укажите артикул товара.")
    if not product_name:
        errors.append("Укажите наименование товара.")

    try:
        price = float(str(payload.get("price", "")).replace(",", "."))
        if price < 0:
            errors.append("Цена товара не может быть отрицательной.")
        price = round(price, 2)
    except ValueError:
        errors.append("Цена товара должна быть числом (допускаются сотые доли, например 4990.50).")
        price = 0.0

    try:
        stock_quantity = int(payload.get("stock_quantity", 0))
        if stock_quantity < 0:
            errors.append("Количество на складе не может быть отрицательным.")
    except (ValueError, TypeError):
        errors.append("Количество на складе должно быть целым неотрицательным числом.")
        stock_quantity = 0

    try:
        discount = float(str(payload.get("discount", 0)).replace(",", "."))
        if discount < 0 or discount > 100:
            errors.append("Действующая скидка должна быть в диапазоне от 0 до 100%.")
    except ValueError:
        errors.append("Действующая скидка должна быть числом от 0 до 100.")
        discount = 0.0

    for field, label in (
        ("category_id", "категорию товара"),
        ("manufacturer_id", "производителя"),
        ("supplier_id", "поставщика"),
        ("unit_id", "единицу измерения"),
    ):
        try:
            int(payload.get(field))
        except (ValueError, TypeError):
            errors.append(f'Выберите корректное значение для поля "{label}".')

    if errors:
        raise ValueError(" ".join(errors))

    return {
        "article": article,
        "product_name": product_name,
        "description": description,
        "price": price,
        "stock_quantity": stock_quantity,
        "discount": discount,
        "category_id": int(payload["category_id"]),
        "manufacturer_id": int(payload["manufacturer_id"]),
        "supplier_id": int(payload["supplier_id"]),
        "unit_id": int(payload["unit_id"]),
    }


def save_uploaded_photo(photo_data_url):
    """Сохраняет загруженное фото в static/images/ с ограничением 300x200 пикселей."""
    if not photo_data_url or "," not in photo_data_url:
        return None
    header, b64_body = photo_data_url.split(",", 1)
    raw_bytes = base64.b64decode(b64_body)
    os.makedirs(IMAGES_DIR, exist_ok=True)
    file_name = f"product_{secrets.token_hex(6)}.jpg"
    target_path = os.path.join(IMAGES_DIR, file_name)

    if Image is not None:
        img = Image.open(io.BytesIO(raw_bytes))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.thumbnail((MAX_PHOTO_WIDTH, MAX_PHOTO_HEIGHT))
        img.save(target_path, format="JPEG", quality=88)
    else:
        ext = "png" if "png" in header.lower() else "jpg"
        file_name = f"product_{secrets.token_hex(6)}.{ext}"
        target_path = os.path.join(IMAGES_DIR, file_name)
        with open(target_path, "wb") as out_file:
            out_file.write(raw_bytes)

    return f"images/{file_name}"


class ShoeStoreHandler(BaseHTTPRequestHandler):
    def log_message(self, format_str, *args):
        return

    def _get_session_token(self):
        cookie_header = self.headers.get("Cookie", "")
        jar = cookies.SimpleCookie()
        jar.load(cookie_header)
        morsel = jar.get("session_token")
        return morsel.value if morsel else None

    def _get_current_user(self):
        token = self._get_session_token()
        if not token:
            return None, None
        with STATE_MUTEX:
            user = SESSIONS.get(token)
        return token, user

    def _send_json(self, data, status_code=200, extra_headers=None):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def _serve_file(self, file_path):
        if not os.path.isfile(file_path):
            self.send_error(404, "Файл не найден")
            return
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            mime_type = "application/octet-stream"
        with open(file_path, "rb") as file_obj:
            content = file_obj.read()
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _require_admin(self):
        _, user = self._get_current_user()
        if user is None or user.get("role_name") != "Администратор":
            self._send_json(
                {
                    "error": 'Доступ запрещен: операция доступна только пользователю с ролью "Администратор".'
                },
                status_code=403,
            )
            return False
        return True

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            self._serve_file(os.path.join(TEMPLATES_DIR, "index.html"))
            return

        if path == "/favicon.ico":
            self._serve_file(os.path.join(IMAGES_DIR, "Icon.ico"))
            return

        if path.startswith("/static/"):
            rel_path = urllib.parse.unquote(path[len("/static/"):])
            safe_path = os.path.normpath(os.path.join(STATIC_DIR, rel_path))
            if not safe_path.startswith(STATIC_DIR):
                self.send_error(403, "Доступ запрещён")
                return
            self._serve_file(safe_path)
            return

        if path == "/api/session":
            _, user = self._get_current_user()
            self._send_json({"user": user})
            return

        if path == "/api/lookups":
            self._send_json(db_service.get_lookups())
            return

        if path == "/api/products":
            _, user = self._get_current_user()
            if user is None:
                self._send_json({"error": "Необходима авторизация или вход в роли гостя."}, status_code=401)
                return

            # Для роли "Гость" поиск, фильтрация и сортировка отключены по условию задания
            if user.get("role_name") == "Гость":
                items = db_service.list_products()
            else:
                search_q = query.get("q", [""])[0]
                supplier_id = query.get("supplier_id", ["all"])[0]
                sort_stock = query.get("sort_stock", [""])[0]
                items = db_service.list_products(
                    search_query=search_q,
                    supplier_id=supplier_id,
                    sort_stock=sort_stock,
                )
            self._send_json({"products": items})
            return

        if path.startswith("/api/products/"):
            _, user = self._get_current_user()
            if user is None:
                self._send_json({"error": "Необходима авторизация."}, status_code=401)
                return
            try:
                product_id = int(path.split("/")[-1])
            except ValueError:
                self._send_json({"error": "Некорректный идентификатор товара."}, status_code=400)
                return
            item = db_service.get_product_by_id(product_id)
            if item is None:
                self._send_json({"error": "Товар не найден."}, status_code=404)
                return
            self._send_json({"product": item})
            return

        self.send_error(404, "Страница не найдена")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            payload = self._read_json_body()
        except Exception:
            self._send_json({"error": "Некорректный формат данных JSON."}, status_code=400)
            return

        if path == "/api/login":
            login = str(payload.get("login", "")).strip()
            password = str(payload.get("password", ""))
            if not login or not password:
                self._send_json(
                    {"error": 'Заполните поля "Логин" и "Пароль" для входа в систему.'},
                    status_code=400,
                )
                return
            user = db_service.authenticate_user(login, password)
            if user is None:
                self._send_json(
                    {
                        "error": "Неверный логин или пароль. Проверьте корректность учетных данных и повторите попытку."
                    },
                    status_code=401,
                )
                return
            token = secrets.token_urlsafe(24)
            with STATE_MUTEX:
                SESSIONS[token] = user
            self._send_json(
                {"user": user},
                extra_headers={"Set-Cookie": f"session_token={token}; Path=/; HttpOnly"},
            )
            return

        if path == "/api/guest":
            guest_user = {
                "user_id": None,
                "full_name": "Гость",
                "login": "guest",
                "role_name": "Гость",
            }
            token = secrets.token_urlsafe(24)
            with STATE_MUTEX:
                SESSIONS[token] = guest_user
            self._send_json(
                {"user": guest_user},
                extra_headers={"Set-Cookie": f"session_token={token}; Path=/; HttpOnly"},
            )
            return

        if path == "/api/logout":
            token, _ = self._get_current_user()
            with STATE_MUTEX:
                if token in SESSIONS:
                    del SESSIONS[token]
                if EDIT_LOCK["token"] == token:
                    EDIT_LOCK["token"] = None
                    EDIT_LOCK["product_id"] = None
            self._send_json(
                {"ok": True},
                extra_headers={"Set-Cookie": "session_token=; Path=/; Max-Age=0"},
            )
            return

        if path == "/api/edit-lock/acquire":
            if not self._require_admin():
                return
            window_id = str(payload.get("window_id", ""))
            product_id = payload.get("product_id")
            now = time.time()
            with STATE_MUTEX:
                lock_active = (
                    EDIT_LOCK["token"] is not None
                    and (now - EDIT_LOCK["updated_at"]) < EDIT_LOCK_TTL_SECONDS
                    and EDIT_LOCK["token"] != window_id
                )
                if lock_active:
                    self._send_json(
                        {
                            "error": "Окно редактирования уже открыто. Закройте текущее окно редактирования товара перед открытием нового."
                        },
                        status_code=409,
                    )
                    return
                EDIT_LOCK["token"] = window_id
                EDIT_LOCK["product_id"] = product_id
                EDIT_LOCK["updated_at"] = now
            self._send_json({"locked": True})
            return

        if path == "/api/edit-lock/release":
            window_id = str(payload.get("window_id", ""))
            with STATE_MUTEX:
                if EDIT_LOCK["token"] == window_id or not window_id:
                    EDIT_LOCK["token"] = None
                    EDIT_LOCK["product_id"] = None
                    EDIT_LOCK["updated_at"] = 0.0
            self._send_json({"released": True})
            return

        if path == "/api/products":
            if not self._require_admin():
                return
            try:
                data = validate_product_payload(payload)
                if payload.get("photo_data"):
                    data["photo_path"] = save_uploaded_photo(payload["photo_data"])
                created = db_service.create_product(data)
                self._send_json({"product": created}, status_code=201)
            except sqlite3.IntegrityError:
                self._send_json(
                    {
                        "error": "Товар с таким артикулом уже существует. Введите уникальный артикул и повторите сохранение."
                    },
                    status_code=409,
                )
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status_code=400)
            return

        self.send_error(404, "Метод не найден")

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/products/"):
            self.send_error(404, "Метод не найден")
            return
        if not self._require_admin():
            return
        try:
            product_id = int(path.split("/")[-1])
            payload = self._read_json_body()
            data = validate_product_payload(payload)
            if payload.get("photo_data"):
                data["photo_path"] = save_uploaded_photo(payload["photo_data"])
            elif payload.get("remove_photo"):
                data["photo_path"] = None
            updated = db_service.update_product(product_id, data)
            self._send_json({"product": updated})
        except sqlite3.IntegrityError:
            self._send_json(
                {
                    "error": "Указанный артикул уже используется другим товаром. Измените артикул и повторите попытку."
                },
                status_code=409,
            )
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status_code=400)

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/products/"):
            self.send_error(404, "Метод не найден")
            return
        if not self._require_admin():
            return
        try:
            product_id = int(path.split("/")[-1])
            db_service.delete_product(product_id)
            self._send_json({"deleted": True})
        except PermissionError as exc:
            self._send_json({"error": str(exc)}, status_code=409)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status_code=404)


def run_server(host="127.0.0.1", port=8000):
    server = ThreadingHTTPServer((host, port), ShoeStoreHandler)
    print(f'ИС "ООО Обувь" запущена: http://{host}:{port}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
    finally:
        server.server_close()


if __name__ == "__main__":
    port_env = int(os.environ.get("PORT", "8000"))
    run_server(port=port_env)
