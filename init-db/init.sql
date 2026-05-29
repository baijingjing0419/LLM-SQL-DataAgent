CREATE DATABASE IF NOT EXISTS retail_analytics_db;
USE retail_analytics_db;
SET NAMES utf8mb4;
-- 1. 创建门店资产表
CREATE TABLE IF NOT EXISTS store_branches (
    store_id INT AUTO_INCREMENT PRIMARY KEY,
    store_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    city VARCHAR(50) NOT NULL,
    opened_date DATE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. 创建销售流水表
CREATE TABLE IF NOT EXISTS sales_orders (
    order_id VARCHAR(50) PRIMARY KEY,
    store_id INT,
    total_amount DECIMAL(10, 2),
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (store_id) REFERENCES store_branches(store_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入模拟商业数据（完美迎合蜜雪冰城、麦当劳等新零售场景）
INSERT INTO store_branches (store_name, region, city, opened_date) VALUES
('蜜雪冰城-上海人民广场店', '华东', '上海', '2023-01-15'),
('蜜雪冰城-杭州西湖店', '华东', '杭州', '2023-05-20'),
('麦当劳-北京王府井店', '华北', '北京', '2022-11-01'),
('麦当劳-广州天河店', '华南', '广州', '2023-03-10');

INSERT INTO sales_orders (order_id, store_id, total_amount, order_date) VALUES
('ORD20260501001', 1, 1500.50, '2026-05-01 12:00:00'),
('ORD20260501002', 2, 2800.00, '2026-05-01 14:30:00'),
('ORD20260502001', 1, 980.00,  '2026-05-02 09:15:00'),
('ORD20260502002', 3, 4500.00, '2026-05-02 18:20:00'),
('ORD20260503001', 4, 3200.00, '2026-05-03 21:00:00');