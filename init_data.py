import os
import pymysql
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv

# 加载 .env 文件中的敏感信息
load_dotenv()
DB_PASS = os.getenv("DB_PASS")
# 连接到本地通过 Docker 暴露的 3307 端口
conn = pymysql.connect(
    host='127.0.0.1',
    port=3307,
    user='root',
    password=DB_PASS, 
    autocommit=True
)
cursor = conn.cursor()

# 1. 创建 API 依赖的数据库
cursor.execute("CREATE DATABASE IF NOT EXISTS retail_analytics_db;")
cursor.execute("USE retail_analytics_db;")

# 2. 创建一张符合 JD 客户背景的销售数据表
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    brand VARCHAR(50) NOT NULL COMMENT '品牌名称',
    region VARCHAR(50) NOT NULL COMMENT '所属大区',
    store_name VARCHAR(100) NOT NULL COMMENT '门店名称',
    sale_date DATE NOT NULL COMMENT '销售日期',
    revenue DECIMAL(10, 2) NOT NULL COMMENT '营业额'
);
""")

# 3. 生成并插入 500 条模拟营业数据
brands = ['蜜雪冰城', '麦当劳', '味全', '雅戈尔']
regions = ['华东', '华南', '华北', '西南']
stores = ['中心店', '步行街店', '大学城店', '高铁站店']

print("正在努力灌入模拟数据...")
for _ in range(500):
    brand = random.choice(brands)
    region = random.choice(regions)
    store = f"{region}{brand}{random.choice(stores)}"
    # 随机生成过去 60 天内的日期
    days_ago = random.randint(0, 60)
    sale_date = (datetime.now() - timedelta(days=days_ago)).strftime('%Y-%m-%d')
    revenue = round(random.uniform(2000, 25000), 2)
    
    cursor.execute(
        "INSERT INTO sales_data (brand, region, store_name, sale_date, revenue) "
        "VALUES (%s, %s, %s, %s, %s)",
        (brand, region, store, sale_date, revenue)
    )

print("✅ 成功创建数据库并插入 500 条模拟营业数据！")
conn.close()