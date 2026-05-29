# 阶段1：依赖构建与缓存优化
FROM python:3.9-slim

WORKDIR /app

# 设置国内清华源加速，避免极端情况下海外源连接超时导致构建失败
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 curl 供 HEALTHCHECK 使用
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制业务源码
COPY . .

EXPOSE 8501

# 健康检查（大厂工程规范必备）
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8501/ || exit 1

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]