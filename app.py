import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser

# 1. 页面基本配置
st.set_page_config(
    page_title="Antigravity LangChain Bot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 加载环境变量
load_dotenv()

# 2. 注入精美的自定义 CSS 样式（玻璃态、渐变色、微动效）
custom_css = """
<style>
    /* 全局主字体与背景微调 */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* 侧边栏美化 */
    [data-testid="stSidebar"] {
        background-color: #0d1117 !important;
        border-right: 1px solid #21262d;
    }
    
    /* 玻璃态顶部 Header */
    .header-container {
        background: linear-gradient(135deg, #7928CA 0%, #FF0080 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px 0 rgba(121, 40, 202, 0.2);
    }
    
    .header-title {
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -1px;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        font-weight: 300;
        opacity: 0.9;
        margin-top: 0.5rem;
    }
    
    /* 对话气泡美化 */
    .stChatMessage {
        border-radius: 12px !important;
        padding: 1rem !important;
        margin-bottom: 1rem !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease;
    }
    
    .stChatMessage:hover {
        transform: translateY(-2px);
    }
    
    /* 状态提示卡片 */
    .info-card {
        background: #1f2937;
        border-left: 5px solid #10b981;
        padding: 1rem;
        border-radius: 8px;
        color: #f3f4f6;
        margin-bottom: 1.5rem;
    }
    
    .warning-card {
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-left: 5px solid #f59e0b;
        padding: 1.2rem;
        border-radius: 8px;
        color: #f3f4f6;
        margin-bottom: 1.5rem;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# 3. 初始化会话状态 (Session State)
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. 侧边栏配置
with st.sidebar:
    st.markdown("<h2 style='color: #FF0080; font-weight: 800;'>⚙️ 配置面板</h2>", unsafe_allow_html=True)
    st.markdown("---")

    # 尝试从环境变量读取默认值
    default_key = os.getenv("OPENAI_API_KEY", "")
    default_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    default_model = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")

    # API 配置项
    api_key = st.text_input("🔑 API Key", value=default_key, type="password", help="在此处输入您的大模型 API 密钥。")
    api_base = st.text_input("🔗 API Base URL", value=default_base,
                             help="例如官方 OpenAI 使用 https://api.openai.com/v1；DeepSeek 使用 https://api.deepseek.com")

    # 模型选择
    model_options = ["gpt-3.5-turbo", "gpt-4o", "gpt-4-turbo", "deepseek-chat", "自定义模型"]
    selected_model_option = st.selectbox("🤖 选择模型", options=model_options, index=0)

    if selected_model_option == "自定义模型":
        model_name = st.text_input("输入自定义模型名称", value=default_model)
    else:
        model_name = selected_model_option

    # 高级参数设置
    st.markdown("<h4 style='color: #7928CA;'>🛠️ 高级参数</h4>", unsafe_allow_html=True)
    temperature = st.slider("Temperature (随机性)", min_value=0.0, max_value=2.0, value=0.7, step=0.1)

    system_prompt = st.text_area(
        "🧠 系统角色 (System Prompt)",
        value="你是一个非常聪明、风趣、善于用简洁语言解释复杂概念的 AI 助手。",
        height=100
    )

    st.markdown("---")
    # 清除对话记录
    if st.button("🗑️ 清空历史对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 5. 主界面渲染
# 渲染渐变大 Header
st.markdown("""
    <div class="header-container">
        <h1 class="header-title">🚀 Antigravity LangChain Bot</h1>
        <div class="header-subtitle">基于 LangChain LCEL 构建的多轮对话交互界面</div>
    </div>
""", unsafe_allow_html=True)

# 检查是否配置了 API Key
if not api_key:
    st.markdown("""
        <div class="warning-card">
            <h4>⚠️ 缺少 API Key</h4>
            <p>请在左侧边栏的 <b>🔑 API Key</b> 中填入您的密钥。如果您是在本地运行，也可以直接在项目的 <b>.env</b> 文件中配置 <b>OPENAI_API_KEY</b>。</p>
            <p>支持官方 OpenAI、DeepSeek、智谱等所有兼容 OpenAI 格式的接口。</p>
        </div>
    """, unsafe_allow_html=True)
    st.stop()

# 6. 显示历史对话记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 7. 用户输入与响应处理
if prompt_input := st.chat_input("和 AI 聊点什么吧..."):
    # 显示用户输入
    st.chat_message("user").write(prompt_input)
    st.session_state.messages.append({"role": "user", "content": prompt_input})

    # 显示 AI 占位符
    with st.chat_message("assistant"):
        response_placeholder = st.empty()

        # 转换历史记录为 LangChain 所需的 Message 对象
        lc_history = []
        for msg in st.session_state.messages[:-1]:  # 不包含刚刚发送的那条
            if msg["role"] == "user":
                lc_history.append(HumanMessage(content=msg["content"]))
            else:
                lc_history.append(AIMessage(content=msg["content"]))

        # 初始化 ChatOpenAI 实例
        try:
            model = ChatOpenAI(
                model=model_name,
                openai_api_key=api_key,
                openai_api_base=api_base,
                temperature=temperature,
                streaming=True
            )

            # 构建对话 Prompt 模板
            prompt_template = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="history"),
                ("user", "{question}")
            ])

            # 构建 LCEL 链
            chain = prompt_template | model | StrOutputParser()

            # 流式处理并实时更新界面
            full_response = ""
            # 我们将当前问题和历史传入链中进行流式生成
            for chunk in chain.stream({
                "history": lc_history,
                "question": prompt_input
            }):
                full_response += chunk
                response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)
            # 保存 AI 回复到会话历史中
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"调用大模型失败: {e}")
            st.info("请检查您在左侧边栏配置的 API Key、API Base URL 以及网络连接是否正确。")
