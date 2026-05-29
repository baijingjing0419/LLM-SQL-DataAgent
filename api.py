from fastapi import FastAPI
from pydantic import BaseModel
import pymysql
import os

app = FastAPI(title="企业级 SQL 执行引擎 API")

# 自动读取 Docker 环境中的数据库配置
DB_HOST = os.getenv("DB_HOST", "sql-agent-db") # Docker 内部网络直接通过容器名访问
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS")
if not DB_PASS:
    raise ValueError("致命错误: 未在环境变量中检测到数据库密码 DB_PASS！")
DB_NAME = os.getenv("DB_NAME", "retail_analytics_db")

class SQLRequest(BaseModel):
    sql_query: str

@app.post("/execute")
def execute_sql(request: SQLRequest):
    try:
        conn = pymysql.connect(
            host=DB_HOST, port=DB_PORT, user=DB_USER,
            password=DB_PASS, database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor
        )
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(request.sql_query)
                result = cursor.fetchall()
        return {"status": "success", "data": result}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}