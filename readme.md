# Gundam Store - Ứng dụng Thương mại Điện tử Gundam Model Kits

## 📋 Mô tả Dự án

Gundam Store là một ứng dụng web bán hàng mô hình Gundam (Gunpla) được xây dựng bằng Python và Flask. Ứng dụng cung cấp:
- Danh sách sản phẩm
- Lọc theo loại mô hình
- Trang chi tiết sản phẩm
- Quản lý giỏ hàng
- Đăng ký/đăng nhập người dùng
- Thay đổi mật khẩu
- Tính năng admin để quản lý sản phẩm

## ✨ Tính năng Chính

### 🛒 Tính năng Người dùng
- Duyệt tất cả sản phẩm và xem sản phẩm nổi bật
- Lọc sản phẩm theo loại: `HG`, `MG`, `RG`, `SD`, `PG`
- Xem chi tiết sản phẩm riêng lẻ
- Đăng ký, đăng nhập và đăng xuất
- Thêm/xóa sản phẩm trong giỏ hàng
- Cập nhật số lượng giỏ hàng
- Thay đổi mật khẩu sau khi đăng nhập
- Phục hồi mật khẩu bằng email và username

### 👨‍💼 Tính năng Quản trị viên
- Quản lý sản phẩm: tạo, chỉnh sửa, xóa sản phẩm
- Upload hình ảnh sản phẩm (png/jpg/jpeg/gif/webp)
- Đánh dấu sản phẩm là nổi bật hoặc đang giảm giá
- Xem danh sách người dùng đã đăng ký

## 🛠️ Công nghệ Sử dụng

- Python 3.x
- Flask
- Flask-SQLAlchemy
- SQLite (mặc định) hoặc PostgreSQL/MySQL qua biến môi trường
- HTML, CSS, JavaScript

## 📁 Cấu trúc Dự án

- `app.py` - ứng dụng Flask chính, route, xác thực, giỏ hàng
- `config.py` - cấu hình Flask và SQLAlchemy
- `models.py` - định nghĩa model `User`, `Product`, `Cart`
- `requirements.txt` - thư viện cần cài đặt
- `templates/` - các template HTML
- `static/` - CSS, JS và ảnh
- `database/sql.sql` - schema SQL mẫu

## 🔧 Cài đặt

### 1. Tạo môi trường ảo

```bash
python -m venv venv
```

### 2. Kích hoạt môi trường ảo

Windows PowerShell:
```powershell
venv\Scripts\Activate.ps1
```

Windows Command Prompt:
```cmd
venv\Scriptsctivate.bat
```

### 3. Cài đặt phụ thuộc

```bash
pip install -r requirements.txt
```

### 4. Cấu hình biến môi trường (tùy chọn)

Mặc định ứng dụng sử dụng SQLite `gundam.db` trong thư mục dự án.
Nếu muốn dùng database khác, đặt biến môi trường:

- `DATABASE_URL` (ví dụ `sqlite:///gundam.db` hoặc `postgresql://user:pass@host/dbname`)
- `SECRET_KEY` (nên thay đổi khi deploy)

### 5. Chạy ứng dụng

```bash
python app.py
```

> Nếu `app.py` không khởi động trực tiếp, có thể chạy:
> ```bash
> python -m flask run
> ```

## 🚀 Sử dụng ứng dụng

- Truy cập: `http://127.0.0.1:5000/`
- Đăng ký tài khoản mới
- Đăng nhập để sử dụng giỏ hàng và thay đổi mật khẩu
- Với tài khoản admin mặc định: `admin` / `admin`
- Admin có quyền truy cập trang quản lý sản phẩm

## 🗄️ Mô hình dữ liệu chính

### Bảng `users`
- `id`: khóa chính
- `username`: tên đăng nhập
- `password`: mật khẩu (chưa mã hoá)
- `email`: email người dùng

### Bảng `products`
- `id`: khóa chính
- `name`: tên sản phẩm
- `price`: giá hiện tại
- `category`: danh mục
- `image`: tên file ảnh
- `description`: mô tả
- `old_price`: giá cũ nếu sản phẩm đang giảm giá
- `type`: loại mô hình (`HG`, `MG`, `RG`, `SD`, `PG`)
- `is_featured`: sản phẩm nổi bật
- `is_sale`: sản phẩm giảm giá

### Bảng `cart`
- `id`: khóa chính
- `user_id`: liên kết tới `users.id`
- `product_id`: liên kết tới `products.id`
- `quantity`: số lượng sản phẩm

## 💡 Ghi chú quan trọng

- Ứng dụng hiện lưu mật khẩu ở dạng plain-text; cần cải thiện bằng mã hoá khi đưa vào production.
- Tài khoản admin mặc định được tạo tự động khi khởi động ứng dụng lần đầu.
- Các file ảnh sản phẩm nên đặt trong `static/images/`.

## 📌 Lệnh hay dùng

```bash
pip install -r requirements.txt
python app.py
```

## 🧩 Mở rộng đề xuất

- Thêm mã hoá mật khẩu với `werkzeug.security`
- Thêm phân trang cho danh sách sản phẩm
- Thêm tìm kiếm sản phẩm
- Triển khai upload ảnh an toàn và xác thực file
- Di chuyển cấu hình database vào `instance/` hoặc `.env`
