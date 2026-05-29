import logging
import traceback
import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import pymysql

# ===========================================
# 全局日志配置
# ===========================================
logger = logging.getLogger("sql-agent-api")
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# 控制台输出
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# 文件输出
file_handler = logging.FileHandler("agent.log", encoding="utf-8")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# ===========================================
# FastAPI 应用初始化
# ===========================================
app = FastAPI(title="企业级 SQL 执行引擎 API")

DB_HOST = os.getenv("DB_HOST", "sql-agent-db")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS")
if not DB_PASS:
    raise ValueError("致命错误: 未在环境变量中检测到数据库密码 DB_PASS！")
DB_NAME = os.getenv("DB_NAME", "retail_analytics_db")
SECRET_API_KEY = os.getenv("API_KEY", "sk-sql-agent-2026-secure-token")

logger.info("SQL 执行引擎启动完成，数据库目标: %s@%s:%s/%s", DB_USER, DB_HOST, DB_PORT, DB_NAME)


class SQLRequest(BaseModel):
    sql_query: str
    user_query: str = ""  # 原始用户自然语言问题，用于错误追溯


@app.post("/execute")
def execute_sql(
    request: SQLRequest,
    x_api_key: str = Header(None, alias="X-API-Key")
):
    if x_api_key != SECRET_API_KEY:
        logger.warning("鉴权失败！非法 API Key: %s", x_api_key)
        raise HTTPException(status_code=401, detail="Unauthorized API Key")

    logger.info("收到 SQL 执行请求 | 用户原始问题: %s", request.user_query or "(未提供)")

    # 记录生成的 SQL
    logger.info("即将执行 SQL: %s", request.sql_query)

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

        logger.info("SQL 执行成功，返回 %d 条记录", len(result))
        return {"status": "success", "data": result}

    except Exception as e:
        logger.error(
            "SQL 执行失败！\n"
            "  用户原始问题: %s\n"
            "  执行的 SQL: %s\n"
            "  错误信息: %s\n"
            "  完整 Traceback:\n%s",
            request.user_query or "(未提供)",
            request.sql_query,
            str(e),
            traceback.format_exc()
        )
        return {
            "status": "error",
            "error_message": str(e),
            "hint": "SQL 执行异常，请检查表名、字段名是否正确，或重写 SQL 后重试"
        }
