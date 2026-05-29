# 基于 LLM Agent 架构的企业级 Text-to-SQL 决策分析专家系统

本系统是一套专为企业级智能数据分析设计的端到端解决方案。系统通过解耦**大模型编排层（BaaS）**与**客户端交互层（Web UI）**，实现了高内聚、低耦合的现代化 AI 落地架构。

用户可以通过自然语言直接下达复杂的业务查询指令，系统将自动推理、生成并执行 SQL 语句，最终输出深度数据洞察与决策分析报告。

## 核心架构与工程亮点

1. **前后端解耦架构**：后台基于 Dify 进行大模型智能体的编排（支持 OpenAI / DeepSeek 双大脑），前端采用云原生标准的高性能 Streamlit 交互组件。
2. **零信任凭证隔离**：系统严禁将 API Key 等机密凭证硬编码在代码中，统一通过 Docker 容器生命周期的环境变量（Environment Variables）实施动态注入。
3. **自闭环数据演练环境**：通过 Docker Compose 矩阵方案，一键拉起搭载了模拟"商业门店流水线"的 MySQL 8.0 关系型数据库，实现开箱即用的技术演示。

## 系统架构

```
用户浏览器 (Streamlit UI :8501)
       |
       | HTTP POST (SSE 流式)
       v
Dify BaaS (LLM 编排层)
       |
       | POST /execute (SQL 执行桥接)
       v
FastAPI SQL Engine (:8000)
       |
       | PyMySQL
       v
MySQL 8.0 (:3306)
```

## 快速启动与环境集成

### 前置条件
- 宿主机已安装 Docker 与 Docker Compose。
- 已在本地或云端部署 Dify，并完成 SQL 智能体应用的编排，获取到 `app-` 开头的 API 密钥。

### 1. 克隆本项目至本地
```bash
git clone https://github.com/你的用户名/LLM-SQL-DataAgent.git
cd LLM-SQL-DataAgent
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 DIFY_API_KEY 和 DB_PASS
```

### 3. 一键启动
```bash
docker compose up -d
```

### 4. 访问服务
- **Streamlit UI**: http://localhost:8501
- **FastAPI 文档**: http://localhost:8000/docs

### 5. (可选) 灌入更多模拟数据
```bash
pip install pymysql python-dotenv
python init_data.py
```

## 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DB_PASS` | MySQL root 密码 | 必填 |
| `DB_HOST` | 数据库主机地址 | `sql-agent-db` |
| `DB_PORT` | 数据库端口 | `3306` |
| `DB_USER` | 数据库用户名 | `root` |
| `DB_NAME` | 数据库名称 | `retail_analytics_db` |
| `DIFY_API_KEY` | Dify 应用 API Key | 必填 |
| `DIFY_API_URL` | Dify API 地址 | `http://host.docker.internal/v1/chat-messages` |

## 项目结构

```
LLM-SQL-DataAgent/
├── app.py                  # Streamlit 前端聊天界面
├── api.py                  # FastAPI SQL 执行引擎
├── Dockerfile              # Streamlit 服务镜像
├── docker-compose.yml      # 三服务编排文件
├── requirements.txt        # Python 依赖
├── .env.example            # 环境变量模板
├── init-db/
│   └── init.sql            # 数据库初始化 SQL
└── init_data.py            # 演示数据生成脚本
```

## 技术栈

- **前端**: Streamlit 1.32.0
- **后端 API**: FastAPI 0.103.2 + Uvicorn 0.23.2
- **LLM 编排**: Dify BaaS (支持 OpenAI / DeepSeek)
- **数据库**: MySQL 8.0
- **连接器**: PyMySQL 1.1.0
- **容器化**: Docker + Docker Compose

## License

MIT License - 详见 [LICENSE](LICENSE) 文件
