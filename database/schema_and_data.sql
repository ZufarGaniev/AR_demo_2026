PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;
CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);
INSERT INTO "categories" VALUES(1,'Женская обувь');
INSERT INTO "categories" VALUES(2,'Мужская обувь');
CREATE TABLE manufacturers (
    manufacturer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer_name TEXT NOT NULL UNIQUE
);
INSERT INTO "manufacturers" VALUES(1,'Kari');
INSERT INTO "manufacturers" VALUES(2,'Marco Tozzi');
INSERT INTO "manufacturers" VALUES(3,'Рос');
INSERT INTO "manufacturers" VALUES(4,'Rieker');
INSERT INTO "manufacturers" VALUES(5,'Alessio Nesca');
INSERT INTO "manufacturers" VALUES(6,'CROSBY');
CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
INSERT INTO "order_items" VALUES(1,1,1,2);
INSERT INTO "order_items" VALUES(2,1,2,2);
INSERT INTO "order_items" VALUES(3,2,3,1);
INSERT INTO "order_items" VALUES(4,2,4,1);
INSERT INTO "order_items" VALUES(5,3,5,10);
INSERT INTO "order_items" VALUES(6,3,6,10);
INSERT INTO "order_items" VALUES(7,4,7,5);
INSERT INTO "order_items" VALUES(8,4,8,4);
INSERT INTO "order_items" VALUES(9,5,1,2);
INSERT INTO "order_items" VALUES(10,5,2,2);
INSERT INTO "order_items" VALUES(11,6,3,1);
INSERT INTO "order_items" VALUES(12,6,4,1);
INSERT INTO "order_items" VALUES(13,7,5,10);
INSERT INTO "order_items" VALUES(14,7,6,10);
INSERT INTO "order_items" VALUES(15,8,7,5);
INSERT INTO "order_items" VALUES(16,8,8,4);
INSERT INTO "order_items" VALUES(17,9,9,5);
INSERT INTO "order_items" VALUES(18,9,10,1);
INSERT INTO "order_items" VALUES(19,10,11,5);
INSERT INTO "order_items" VALUES(20,10,12,5);
CREATE TABLE order_statuses (
    status_id INTEGER PRIMARY KEY AUTOINCREMENT,
    status_name TEXT NOT NULL UNIQUE
);
INSERT INTO "order_statuses" VALUES(1,'Завершен');
INSERT INTO "order_statuses" VALUES(2,'Новый');
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_date TEXT NOT NULL,
    delivery_date TEXT NOT NULL,
    pickup_point_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    pickup_code INTEGER NOT NULL,
    status_id INTEGER NOT NULL,
    FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(pickup_point_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (status_id) REFERENCES order_statuses(status_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
INSERT INTO "orders" VALUES(1,'2025-02-27','2025-04-20',1,4,901,1);
INSERT INTO "orders" VALUES(2,'2022-09-28','2025-04-21',11,1,902,1);
INSERT INTO "orders" VALUES(3,'2025-03-21','2025-04-22',2,2,903,1);
INSERT INTO "orders" VALUES(4,'2025-02-20','2025-04-23',11,3,904,1);
INSERT INTO "orders" VALUES(5,'2025-03-17','2025-04-24',2,4,905,1);
INSERT INTO "orders" VALUES(6,'2025-03-01','2025-04-25',15,1,906,1);
INSERT INTO "orders" VALUES(7,'2025-02-28','2025-04-26',3,2,907,1);
INSERT INTO "orders" VALUES(8,'2025-03-31','2025-04-27',19,3,908,2);
INSERT INTO "orders" VALUES(9,'2025-04-02','2025-04-28',5,4,909,2);
INSERT INTO "orders" VALUES(10,'2025-04-03','2025-04-29',19,4,910,2);
CREATE TABLE pickup_points (
    pickup_point_id INTEGER PRIMARY KEY AUTOINCREMENT,
    address TEXT NOT NULL UNIQUE
);
INSERT INTO "pickup_points" VALUES(1,'420151, г. Лесной, ул. Вишневая, 32');
INSERT INTO "pickup_points" VALUES(2,'125061, г. Лесной, ул. Подгорная, 8');
INSERT INTO "pickup_points" VALUES(3,'630370, г. Лесной, ул. Шоссейная, 24');
INSERT INTO "pickup_points" VALUES(4,'400562, г. Лесной, ул. Зеленая, 32');
INSERT INTO "pickup_points" VALUES(5,'614510, г. Лесной, ул. Маяковского, 47');
INSERT INTO "pickup_points" VALUES(6,'410542, г. Лесной, ул. Светлая, 46');
INSERT INTO "pickup_points" VALUES(7,'620839, г. Лесной, ул. Цветочная, 8');
INSERT INTO "pickup_points" VALUES(8,'443890, г. Лесной, ул. Коммунистическая, 1');
INSERT INTO "pickup_points" VALUES(9,'603379, г. Лесной, ул. Спортивная, 46');
INSERT INTO "pickup_points" VALUES(10,'603721, г. Лесной, ул. Гоголя, 41');
INSERT INTO "pickup_points" VALUES(11,'410172, г. Лесной, ул. Северная, 13');
INSERT INTO "pickup_points" VALUES(12,'614611, г. Лесной, ул. Молодежная, 50');
INSERT INTO "pickup_points" VALUES(13,'454311, г.Лесной, ул. Новая, 19');
INSERT INTO "pickup_points" VALUES(14,'660007, г.Лесной, ул. Октябрьская, 19');
INSERT INTO "pickup_points" VALUES(15,'603036, г. Лесной, ул. Садовая, 4');
INSERT INTO "pickup_points" VALUES(16,'394060, г.Лесной, ул. Фрунзе, 43');
INSERT INTO "pickup_points" VALUES(17,'410661, г. Лесной, ул. Школьная, 50');
INSERT INTO "pickup_points" VALUES(18,'625590, г. Лесной, ул. Коммунистическая, 20');
INSERT INTO "pickup_points" VALUES(19,'625683, г. Лесной, ул. 8 Марта');
INSERT INTO "pickup_points" VALUES(20,'450983, г.Лесной, ул. Комсомольская, 26');
INSERT INTO "pickup_points" VALUES(21,'394782, г. Лесной, ул. Чехова, 3');
INSERT INTO "pickup_points" VALUES(22,'603002, г. Лесной, ул. Дзержинского, 28');
INSERT INTO "pickup_points" VALUES(23,'450558, г. Лесной, ул. Набережная, 30');
INSERT INTO "pickup_points" VALUES(24,'344288, г. Лесной, ул. Чехова, 1');
INSERT INTO "pickup_points" VALUES(25,'614164, г.Лесной,  ул. Степная, 30');
INSERT INTO "pickup_points" VALUES(26,'394242, г. Лесной, ул. Коммунистическая, 43');
INSERT INTO "pickup_points" VALUES(27,'660540, г. Лесной, ул. Солнечная, 25');
INSERT INTO "pickup_points" VALUES(28,'125837, г. Лесной, ул. Шоссейная, 40');
INSERT INTO "pickup_points" VALUES(29,'125703, г. Лесной, ул. Партизанская, 49');
INSERT INTO "pickup_points" VALUES(30,'625283, г. Лесной, ул. Победы, 46');
INSERT INTO "pickup_points" VALUES(31,'614753, г. Лесной, ул. Полевая, 35');
INSERT INTO "pickup_points" VALUES(32,'426030, г. Лесной, ул. Маяковского, 44');
INSERT INTO "pickup_points" VALUES(33,'450375, г. Лесной ул. Клубная, 44');
INSERT INTO "pickup_points" VALUES(34,'625560, г. Лесной, ул. Некрасова, 12');
INSERT INTO "pickup_points" VALUES(35,'630201, г. Лесной, ул. Комсомольская, 17');
INSERT INTO "pickup_points" VALUES(36,'190949, г. Лесной, ул. Мичурина, 26');
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT NOT NULL UNIQUE,
    product_name TEXT NOT NULL,
    unit_id INTEGER NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    supplier_id INTEGER NOT NULL,
    manufacturer_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    discount REAL NOT NULL DEFAULT 0 CHECK (discount >= 0 AND discount <= 100),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    description TEXT NOT NULL DEFAULT '',
    photo_path TEXT,
    FOREIGN KEY (unit_id) REFERENCES units(unit_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(manufacturer_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
INSERT INTO "products" VALUES(1,'А112Т4','Ботинки',1,4990.0,1,1,1,3.0,6,'Женские Ботинки демисезонные kari','images/1.jpg');
INSERT INTO "products" VALUES(2,'F635R4','Ботинки',1,3244.0,2,2,1,2.0,13,'Ботинки Marco Tozzi женские демисезонные, размер 39, цвет бежевый','images/2.jpg');
INSERT INTO "products" VALUES(3,'H782T5','Туфли',1,4499.0,1,1,2,4.0,5,'Туфли kari мужские классика MYZ21AW-450A, размер 43, цвет: черный','images/3.jpg');
INSERT INTO "products" VALUES(4,'G783F5','Ботинки',1,5900.0,1,3,2,2.0,8,'Мужские ботинки Рос-Обувь кожаные с натуральным мехом','images/4.jpg');
INSERT INTO "products" VALUES(5,'J384T6','Ботинки',1,3800.0,2,4,2,2.0,16,'B3430/14 Полуботинки мужские Rieker','images/5.jpg');
INSERT INTO "products" VALUES(6,'D572U8','Кроссовки',1,4100.0,2,3,2,3.0,6,'129615-4 Кроссовки мужские','images/6.jpg');
INSERT INTO "products" VALUES(7,'F572H7','Туфли',1,2700.0,1,2,1,2.0,14,'Туфли Marco Tozzi женские летние, размер 39, цвет черный','images/7.jpg');
INSERT INTO "products" VALUES(8,'D329H3','Полуботинки',1,1890.0,2,5,1,4.0,4,'Полуботинки Alessio Nesca женские 3-30797-47, размер 37, цвет: бордовый','images/8.jpg');
INSERT INTO "products" VALUES(9,'B320R5','Туфли',1,4300.0,1,4,1,2.0,6,'Туфли Rieker женские демисезонные, размер 41, цвет коричневый','images/9.jpg');
INSERT INTO "products" VALUES(10,'G432E4','Туфли',1,2800.0,1,1,1,3.0,15,'Туфли kari женские TR-YR-413017, размер 37, цвет: черный','images/10.jpg');
INSERT INTO "products" VALUES(11,'S213E3','Полуботинки',1,2156.0,2,6,2,3.0,6,'407700/01-01 Полуботинки мужские CROSBY',NULL);
INSERT INTO "products" VALUES(12,'E482R4','Полуботинки',1,1800.0,1,1,1,2.0,14,'Полуботинки kari женские MYZ20S-149, размер 41, цвет: черный',NULL);
INSERT INTO "products" VALUES(13,'S634B5','Кеды',1,5500.0,2,6,2,3.0,6,'Кеды Caprice мужские демисезонные, размер 42, цвет черный',NULL);
INSERT INTO "products" VALUES(14,'K345R4','Полуботинки',1,2100.0,2,6,2,2.0,3,'407700/01-02 Полуботинки мужские CROSBY',NULL);
INSERT INTO "products" VALUES(15,'O754F4','Туфли',1,5400.0,2,4,1,4.0,18,'Туфли женские демисезонные Rieker артикул 55073-68/37',NULL);
INSERT INTO "products" VALUES(16,'G531F4','Ботинки',1,6600.0,1,1,1,2.0,9,'Ботинки женские зимние ROMER арт. 893167-01 Черный',NULL);
INSERT INTO "products" VALUES(17,'J542F5','Тапочки',1,500.0,1,1,2,3.0,12,'Тапочки мужские Арт.70701-55-67син р.41',NULL);
INSERT INTO "products" VALUES(18,'B431R5','Ботинки',1,2700.0,2,4,2,2.0,5,'Мужские кожаные ботинки/мужские ботинки',NULL);
INSERT INTO "products" VALUES(19,'P764G4','Туфли',1,6800.0,1,6,1,3.0,15,'Туфли женские, ARGO, размер 38',NULL);
INSERT INTO "products" VALUES(20,'C436G5','Ботинки',1,10200.0,1,5,1,2.0,9,'Ботинки женские, ARGO, размер 40',NULL);
INSERT INTO "products" VALUES(21,'F427R5','Ботинки',1,11800.0,2,4,1,4.0,11,'Ботинки на молнии с декоративной пряжкой FRAU',NULL);
INSERT INTO "products" VALUES(22,'N457T5','Полуботинки',1,4600.0,1,6,1,3.0,13,'Полуботинки Ботинки черные зимние, мех',NULL);
INSERT INTO "products" VALUES(23,'D364R4','Туфли',1,12400.0,1,1,1,2.0,5,'Туфли Luiza Belly женские Kate-lazo черные из натуральной замши',NULL);
INSERT INTO "products" VALUES(24,'S326R5','Тапочки',1,9900.0,2,6,2,3.0,15,'Мужские кожаные тапочки "Профиль С.Дали"',NULL);
INSERT INTO "products" VALUES(25,'L754R4','Полуботинки',1,1700.0,1,1,1,2.0,7,'Полуботинки kari женские WB2020SS-26, размер 38, цвет: черный',NULL);
INSERT INTO "products" VALUES(26,'M542T5','Кроссовки',1,2800.0,2,4,2,5.0,3,'Кроссовки мужские TOFA',NULL);
INSERT INTO "products" VALUES(27,'D268G5','Туфли',1,4399.0,2,4,1,3.0,12,'Туфли Rieker женские демисезонные, размер 36, цвет коричневый',NULL);
INSERT INTO "products" VALUES(28,'T324F5','Сапоги',1,4699.0,1,6,1,2.0,5,'Сапоги замша Цвет: синий',NULL);
INSERT INTO "products" VALUES(29,'K358H6','Тапочки',1,599.0,1,4,2,3.0,2,'Тапочки мужские син р.41',NULL);
INSERT INTO "products" VALUES(30,'H535R5','Ботинки',1,2300.0,2,4,1,2.0,7,'Женские Ботинки демисезонные',NULL);
CREATE TABLE roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT NOT NULL UNIQUE
);
INSERT INTO "roles" VALUES(1,'Администратор');
INSERT INTO "roles" VALUES(2,'Менеджер');
INSERT INTO "roles" VALUES(3,'Авторизированный клиент');
CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL UNIQUE
);
INSERT INTO "suppliers" VALUES(1,'Kari');
INSERT INTO "suppliers" VALUES(2,'Обувь для вас');
CREATE TABLE units (
    unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    unit_name TEXT NOT NULL UNIQUE
);
INSERT INTO "units" VALUES(1,'шт.');
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON UPDATE CASCADE ON DELETE RESTRICT
);
INSERT INTO "users" VALUES(1,1,'Никифорова Весения Николаевна','94d5ous@gmail.com','uzWC67');
INSERT INTO "users" VALUES(2,1,'Сазонов Руслан Германович','uth4iz@mail.com','2L6KZG');
INSERT INTO "users" VALUES(3,1,'Одинцов Серафим Артёмович','yzls62@outlook.com','JlFRCZ');
INSERT INTO "users" VALUES(4,2,'Степанов Михаил Артёмович','1diph5e@tutanota.com','8ntwUp');
INSERT INTO "users" VALUES(5,2,'Ворсин Петр Евгеньевич','tjde7c@yahoo.com','YOyhfR');
INSERT INTO "users" VALUES(6,2,'Старикова Елена Павловна','wpmrc3do@tutanota.com','RSbvHv');
INSERT INTO "users" VALUES(7,3,'Михайлюк Анна Вячеславовна','5d4zbu@tutanota.com','rwVDh9');
INSERT INTO "users" VALUES(8,3,'Ситдикова Елена Анатольевна','ptec8ym@yahoo.com','LdNyos');
INSERT INTO "users" VALUES(9,3,'Ворсин Петр Евгеньевич','1qz4kw@mail.com','gynQMT');
INSERT INTO "users" VALUES(10,3,'Старикова Елена Павловна','4np6se@mail.com','AtnDjr');
CREATE INDEX idx_users_login ON users(login);
CREATE INDEX idx_products_article ON products(article);
CREATE INDEX idx_products_supplier ON products(supplier_id);
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('roles',3);
INSERT INTO "sqlite_sequence" VALUES('users',10);
INSERT INTO "sqlite_sequence" VALUES('pickup_points',36);
INSERT INTO "sqlite_sequence" VALUES('units',1);
INSERT INTO "sqlite_sequence" VALUES('suppliers',2);
INSERT INTO "sqlite_sequence" VALUES('manufacturers',6);
INSERT INTO "sqlite_sequence" VALUES('categories',2);
INSERT INTO "sqlite_sequence" VALUES('products',30);
INSERT INTO "sqlite_sequence" VALUES('order_statuses',2);
INSERT INTO "sqlite_sequence" VALUES('orders',10);
INSERT INTO "sqlite_sequence" VALUES('order_items',20);
COMMIT;
