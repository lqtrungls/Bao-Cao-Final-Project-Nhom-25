-- Tạo database
CREATE DATABASE IF NOT EXISTS gundam_store; 
--  nếu mà chưa có data gundam_store thì nó sẽ tạo db tên gundam_store
USE gundam_store;

-- Tạo bảng products
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT, 
    -- auto_incre.. là tự tăng 
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(50),
    image VARCHAR(255),
    description TEXT,
    old_price DECIMAL(10,2) DEFAULT NULL,
    type VARCHAR(10) DEFAULT 'HG',
    is_featured BOOLEAN DEFAULT FALSE,
    is_sale BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chèn dữ liệu mẫu
INSERT INTO products (name, price, category, image, description, old_price, type, is_featured, is_sale) VALUES
('RX-78-2 Gundam (HG 1/144)', 350000, 'Gundam', 'RX-78-2 Gundam.avif', 'Mô hình Gundam cổ điển.', NULL, 'HG', 1, 0),
('Strike Freedom Gundam (MGEX)', 1950000, 'Gundam', 'Strike Freedom Gundam.png', 'Phiên bản cao cấp.', NULL, 'MG', 1, 0),
('Gundam Barbatos Lupus (HG)', 480000, 'Gundam', 'Gundam Barbatos Lupus.webp', 'Từ Iron-Blooded Orphans.', 520000, 'HG', 1, 1),
('Unicorn Gundam (RG)', 1050000, 'Gundam', 'Unicorn Gundam.jpg', 'Chuyển đổi Psycho-Frame.', 1200000, 'RG', 1, 1),
('Wing Gundam Zero EW (MG)', 1100000, 'Gundam', 'Wing Gundam Zero EW.jpg', 'Endless Waltz.', 1300000, 'MG', 1, 1),
('Zaku II Green (HG)', 320000, 'Zaku', 'Zaku II Green.jpg', 'Mô hình Zaku cổ điển.', NULL, 'HG', 1, 0),
('Gundam Exia (MG)', 850000, 'Gundam', 'Gundam Exia.jpg', 'Mô hình MG chi tiết cao.', NULL, 'MG', 0, 0),
('Sazabi Ver.Ka (MG)', 2200000, 'Gundam', 'Sazabi Ver.Ka.jpg', 'Phiên bản Ver.Ka cao cấp.', NULL, 'MG', 0, 0),
('SD Gundam Unicorn', 250000, 'Gundam', 'SD Unicorn.jpg', 'Mô hình SD dễ thương.', NULL, 'SD', 0, 0),
('PG Unleashed RX-78-2', 6500000, 'Gundam', 'PG Unleashed.jpg', 'Phiên bản Perfect Grade cao cấp nhất.', NULL, 'PG', 0, 0);

-- Thêm bảng cart vào database
CREATE TABLE IF NOT EXISTS cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);