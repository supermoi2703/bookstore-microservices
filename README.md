# BookStore Microservices

Hệ thống quản lý nhà sách theo kiến trúc **microservices** (Django + MariaDB) với nhiều dịch vụ nhỏ độc lập liên kết qua API.

---

## 🧩 Cấu trúc dự án

```
bookstore-micro-05/
├── book-service/           # Quản lý sách (port 8001)
├── cart-service/           # Quản lý giỏ hàng (port 8002)
├── customer-service/       # Quản lý tài khoản (port 8003)
├── order-service/          # Quản lý đơn hàng (port 8004)
├── pay-service/            # Thanh toán (port 8005)
├── ship-service/           # Giao hàng (port 8006)
├── comment-rate-service/   # Đánh giá/điểm (port 8007)
├── staff-service/          # Quản lý nhân sự (port 8008)
├── manager-service/        # Dashboard / tổng hợp (port 8009)
├── catalog-service/        # Catalog (port 8010)
├── recommender-ai-service/ # Gợi ý (port 8011)
├── gateway/                # API Gateway + Web UI (port 8000)
├── docker-compose.yml      # Tập hợp mọi container
├── create_databases.sql    # Script tạo databases
└── requirements.txt        # Dependencies (dùng khi chạy local)
```

---

## ✅ Yêu cầu hệ thống

- Docker (với Docker Compose)
- (Tùy chọn) Python 3.11+ nếu muốn chạy từng service bằng `manage.py runserver`

---

## 🚀 Chạy toàn bộ hệ thống (Docker Compose)

### 1) Khởi động toàn bộ services

```bash
cd <path-to>/bookstore-micro-05
docker compose up -d
```

Hai điều quan trọng:
- MariaDB sẽ chạy trong container `bookstore_db`.
- Các service Django sẽ chạy trong các container riêng, được expose ra các cổng 8000–8011.

### 2) Kiểm tra trạng thái

```bash
docker compose ps
```

### 3) Chạy migrations (chỉ cần khi lần đầu hoặc thay đổi schema)

```bash
docker compose exec -T book python manage.py migrate
docker compose exec -T cart python manage.py migrate
docker compose exec -T customer python manage.py migrate
# ...và tương tự cho các service khác nếu cần
```

### 4) Nạp dữ liệu mẫu (seed data)

```bash
docker compose exec -T book python populate_books.py
```

> Nếu bạn thêm các script `populate_*.py` khác (customer/cart/order...), hãy xây dựng lại container (build) và chạy lại script tương tự.

---

## 🧰 Xem dữ liệu trong database (MariaDB)

### A) Dùng MySQL CLI trong container

```bash
docker exec -it bookstore_db mysql -u root -proot123456
```

```sql
SHOW DATABASES;
USE book_db;
SHOW TABLES;
SELECT * FROM books_book LIMIT 10;
```

### B) Dùng GUI (DBeaver / TablePlus / HeidiSQL)

- Host: `127.0.0.1`
- Port: `3307`
- User: `root`
- Password: `root123456`

---

## 🌐 Các service & URL (Docker)

| Service | URL | Mô tả |
|--------|-----|-------|
| Gateway | http://localhost:8000 | Web UI + API aggregator |
| Book | http://localhost:8001 | Book API |
| Cart | http://localhost:8002 | Cart API |
| Customer | http://localhost:8003 | Customer API |
| Order | http://localhost:8004 | Order API |
| Pay | http://localhost:8005 | Payment API |
| Ship | http://localhost:8006 | Shipping API |
| Review | http://localhost:8007 | Review API |
| Staff | http://localhost:8008 | Staff API |
| Manager | http://localhost:8009 | Manager/Dashboard |
| Catalog | http://localhost:8010 | Catalog API |
| Recommender | http://localhost:8011 | Recommender API |

---

## 🧪 Một số API cơ bản

### Customer Service — `http://localhost:8003`

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| POST | `/api/customers/register/` | Đăng ký tài khoản |
| POST | `/api/customers/login/` | Đăng nhập |
| GET | `/api/customers/` | Danh sách customers |
| GET | `/api/customers/<id>/` | Chi tiết customer |

### Book Service — `http://localhost:8001`

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/api/books/` | Danh sách sách (`?search=` & `?category=`) |
| GET | `/api/books/<id>/` | Chi tiết sách |
| POST | `/api/books/` | Thêm sách mới |
| PUT | `/api/books/<id>/stock/` | Cập nhật tồn kho |
| GET | `/api/categories/` | Danh sách danh mục |

### Cart Service — `http://localhost:8002`

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/api/carts/<customer_id>/` | Xem giỏ hàng |
| POST | `/api/carts/<customer_id>/` | Thêm sách vào giỏ |
| DELETE | `/api/carts/<customer_id>/` | Xóa toàn bộ giỏ hàng |
| PUT | `/api/carts/items/<item_id>/update/` | Cập nhật số lượng |
| DELETE | `/api/carts/items/<item_id>/` | Xóa 1 item |

---

## 🔧 Cấu hình Database (Django)

Mỗi service dùng MySQL (MariaDB) và cấu hình tương tự:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': '<service>_db',
        'USER': 'root',
        'PASSWORD': 'root123456',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

> Trong Docker Compose, `HOST` sẽ là `db` (service name).

---

## 🔄 Reset database (làm lại từ đầu)

```bash
docker exec bookstore_db mysql -u root -proot123456 -e "
DROP DATABASE IF EXISTS customer_db;
DROP DATABASE IF EXISTS book_db;
DROP DATABASE IF EXISTS cart_db;
DROP DATABASE IF EXISTS order_db;
DROP DATABASE IF EXISTS pay_db;
DROP DATABASE IF EXISTS ship_db;
DROP DATABASE IF EXISTS review_db;
DROP DATABASE IF EXISTS staff_db;
DROP DATABASE IF EXISTS manager_db;
DROP DATABASE IF EXISTS catalog_db;
DROP DATABASE IF EXISTS recommender_db;
CREATE DATABASE customer_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE book_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE cart_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE order_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE pay_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE ship_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE review_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE staff_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE manager_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE catalog_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE recommender_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

Sau đó chạy lại migrations và seed data (nếu cần).
