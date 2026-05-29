# 基于 LLM Agent 架构的企业级 Text-to-SQL 决策分析专家系统

本系统是一套专为企业级智能数据分析设计的端到端解决方案。系统通过解耦**大模型编排层（BaaS）**与**客户端交互层（Web UI）**，实现了高内聚、低耦合的现代化 AI 落地架构。

用户可以通过自然语言直接下达复杂的业务查询指令，系统将自动推理、生成并执行 SQL 语句，最终输出深度数据洞察与决策分析报告。

## 核心架构与工程亮点

1. **前后端解耦架构**：后台基于 Dify 进行大模型智能体的编排（支持 OpenAI / DeepSeek 双大脑），前端采用云原生标准的高性能 Streamlit 交互组件。
2. **零信任凭证隔离**：系统严禁将 API Key 等机密凭证硬编码在代码中，统一通过 Docker 容器生命周期的环境变量（Environment Variables）实施动态注入。
3. **企业级异常日志监控**：FastAPI 引擎内置 logging 框架，双通道输出（控制台 + `agent.log` 文件），SQL 执行异常时自动记录完整上下文（用户原始问题、生成的 SQL、Traceback），确保问题可追溯。
4. **零幻觉 Prompt 模板**：提供 `DIFY_PROMPT_TEMPLATE.md`，从数据库 DDL 自动提取表结构并嵌入 System Prompt，通过强约束指令杜绝大模型捏造不存在的表和字段。
5. **自闭环数据演练环境**：通过 Docker Compose 矩阵方案，一键拉起搭载了模拟"商业门店流水线"的 MySQL 8.0 关系型数据库，数据卷持久化确保重启不丢失。

## 系统架构

```
用户浏览器 (Streamlit UI :8501)
       |
       | HTTP POST (SSE 流式)
       v
Dify BaaS (LLM 编排层)
       |
       | POST /execute (含 user_query 上下文)
       v
FastAPI SQL Engine (:8000) ── 日志 → agent.log
       |
       | PyMySQL
       v
MySQL 8.0 (:3306, 数据卷持久化)
```

## 快速启动与环境集成

### 前置条件
- 宿主机已安装 Docker 与 Docker Compose。
- 已在本地或云端部署 Dify，并完成 SQL 智能体应用的编排，获取到 `app-` 开头的 API 密钥。

### 1. 克隆本项目至本地
```bash
git clone https://github.com/baijingjing0419/LLM-SQL-DataAgent.git
cd LLM-SQL-DataAgent
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 DIFY_API_KEY 和 DB_PASS
```

### 3. 配置 Dify System Prompt
将 `DIFY_PROMPT_TEMPLATE.md` 中的完整 Prompt 复制到 Dify 应用的「系统提示词」配置中，确保 LLM 严格遵循数据库 Schema 约束。

### 4. 一键启动
```bash
docker compose up -d
```

### 5. 访问服务
- **Streamlit UI**: http://localhost:8501
- **FastAPI 文档**: http://localhost:8000/docs

### 6. (可选) 灌入更多模拟数据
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

## API 接口

### POST /execute

执行 SQL 查询并返回结果。

**请求体：**
```json
{
  "sql_query": "SELECT * FROM store_branches WHERE region = '华东'",
  "user_query": "华东地区有哪些门店？（可选，用于错误追溯）"
}
```

**成功响应：**
```json
{
  "status": "success",
  "data": [...]
}
```

**失败响应：**
```json
{
  "status": "error",
  "error_message": "...",
  "hint": "SQL 执行异常，请检查表名、字段名是否正确，或重写 SQL 后重试"
}
```

## 项目结构

```
LLM-SQL-DataAgent/
├── app.py                     # Streamlit 前端聊天界面
├── api.py                     # FastAPI SQL 执行引擎（含日志监控）
├── DIFY_PROMPT_TEMPLATE.md    # Dify 防幻觉 System Prompt 模板
├── Dockerfile                 # Streamlit 服务镜像
├── docker-compose.yml         # 三服务编排（含数据卷持久化）
├── requirements.txt           # Python 依赖
├── .env.example               # 环境变量模板
├── init-db/
│   └── init.sql               # 数据库初始化 SQL（DDL）
└── init_data.py               # 演示数据生成脚本
```

## 技术栈

- **前端**: Streamlit 1.32.0
- **后端 API**: FastAPI 0.103.2 + Uvicorn 0.23.2
- **LLM 编排**: Dify BaaS (支持 OpenAI / DeepSeek)
- **数据库**: MySQL 8.0
- **连接器**: PyMySQL 1.1.0
- **日志框架**: Python logging (控制台 + 文件双通道)
- **容器化**: Docker + Docker Compose

## License

MIT License - 详见 [LICENSE](LICENSE) 文件
