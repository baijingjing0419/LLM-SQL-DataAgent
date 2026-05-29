import os
import streamlit as st
import requests
import json
import re

# 从环境变量中读取配置，若无则使用默认值
DIFY_API_URL = os.getenv("DIFY_API_URL", "http://host.docker.internal/v1/chat-messages")
DIFY_API_KEY = os.getenv("DIFY_API_KEY", "")

st.set_page_config(
    page_title="📊 智能企业数据分析 Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 隐藏原生 Streamlit 元素并优化全局样式
st.markdown("""
    <style>
    /* 隐藏右上角菜单和部署按钮 */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    /* 隐藏底部水印 */
    footer {visibility: hidden;}
    /* 优化输入框的焦点光晕颜色 */
    .stChatInputContainer { border-top: 1px solid rgba(250, 250, 250, 0.1); }
    </style>
    """, unsafe_allow_html=True)

# 侧边栏配置栏（展现工程化细节）
with st.sidebar:
    st.header("⚙️ 引擎配置")
    st.markdown("---")
    st.success("后端引擎: Dify BaaS")
    st.info(f"API 端点: \n`{DIFY_API_URL}`")
    
    # 允许在前端动态微调或检查Key状态
    if not DIFY_API_KEY:
        st.warning("⚠️ 未检测到环境变量中的 API Key，请在下方手动输入：")
        input_key = st.text_input("Dify API Key", type="password")
        if input_key:
            DIFY_API_KEY = input_key
    else:
        st.write("✅ API 凭证加载成功")

st.title("📊 智能企业数据分析 Agent")
st.caption("基于大模型 Agent 架构，实现自然语言到 SQL 的自动转换、执行与可视化洞察。")

# 初始化上下文聊天历史
if "messages" not in st.session_state:
    st.session_state.messages = []

# 如果当前没有任何历史消息，展示高级引导页
if len(st.session_state.messages) == 0:
    st.info("""
    👋 **欢迎使用新一代企业级 AI 决策分析大脑！** 我已连接至后台商业数据库。请直接使用自然语言向我提问，我将为您自动生成 SQL、执行查询并输出数据洞察。
    
    **💡 您可以尝试这样问我：**
    * 📊 帮我统计一下，华东地区销量排名前三的门店是哪几家？
    * 📈 数据库里麦当劳和蜜雪冰城的总营业额分别是多少？
    * 🏪 检索一下杭州西湖店近期的销售流水数据。
    """)

# 渲染历史消息 (带头像)
for message in st.session_state.messages:
    avatar_icon = "🧑‍💻" if message["role"] == "user" else "🧠"
    with st.chat_message(message["role"], avatar=avatar_icon):
        st.markdown(message["content"], unsafe_allow_html=True)

# 用户交互入口
if prompt := st.chat_input("请输入您的数据查询需求... (例如: 统计近期华东地区销量排名前三的门店)"):
    # 展示用户输入 (带头像)
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 构建标准 Dify API 请求体
    # 构建标准 Dify API 请求体
    headers = {
        "Authorization": f"Bearer {DIFY_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 👈 修改 1：将 blocking 改为 streaming
    payload = {
        "inputs": {},
        "query": prompt,
        "response_mode": "streaming", 
        "user": "github-reviewer"
    }

    # 发起请求并处理流式响应 (带头像)
    with st.chat_message("assistant", avatar="🧠"):
        answer_placeholder = st.empty() # 用于动态渲染打字机效果
        full_answer = ""
        
        with st.spinner("Agent 正在深度思考、生成并执行 SQL..."):
            try:
                # 👈 修改 2：增加 stream=True 参数
                response = requests.post(DIFY_API_URL, headers=headers, json=payload, stream=True, timeout=120)
                response.raise_for_status()
                
                # 👈 修改 3：解析 SSE 流数据
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data:'):
                            # 提取 data: 后面的 JSON 字符串
                            json_str = decoded_line.replace('data:', '', 1).strip()
                            try:
                                data_json = json.loads(json_str)
                                # 累加并展示大模型返回的内容块
                                if 'answer' in data_json:
                                    full_answer += data_json['answer']
                                    # 加上 ▌ 光标，实现极客感的打字机效果
                                    answer_placeholder.markdown(full_answer + " ▌") 
                            except json.JSONDecodeError:
                                continue
                                
                # 最终输出完成，开始清洗和渲染大模型输出
                
                # 1. 终极暴力清洗：拦截大模型泄露的各类底层调用标签
                clean_answer = re.sub(
                    r'[<~]\s*\|\s*DSML\s*\|\s*\|\s*tool_calls\s*[>~].*?(?:[<~]\s*/?\s*\|\s*DSML\s*\|\s*\|\s*tool_calls\s*[>~]|$)', 
                    '', 
                    full_answer, 
                    flags=re.DOTALL | re.IGNORECASE
                )
                clean_answer = re.sub(
                    r'[<~]\s*/?\s*\|\s*DSML[^>~]*[>~]', 
                    '', 
                    clean_answer,
                    flags=re.IGNORECASE
                )

                # 2. 处理 <think> 标签（转为优雅的折叠面板）
                display_answer = re.sub(
                    r'<think>(.*?)</think>', 
                    r'<details><summary>🤔 点击查看 Agent 思考过程</summary>\n\n\1\n\n</details>', 
                    clean_answer, 
                    flags=re.DOTALL
                )
                
                answer_placeholder.markdown(display_answer, unsafe_allow_html=True)
                st.session_state.messages.append({"role": "assistant", "content": display_answer})
                
            except requests.exceptions.RequestException as e:
                error_details = e.response.text if hasattr(e, 'response') and e.response is not None else str(e)
                st.error(f"❌ API 调用失败！\n\n详细错误: {error_details}")