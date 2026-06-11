# LangChain Python 极简交互示例

本项目提供了两个简单的 LangChain 交互示例，分别是一个 **命令行 (CLI) 终端聊天链** 和一个 **网页端 (Streamlit) 交互式聊天应用**。二者均基于最新的 LangChain LCEL (LangChain Expression Language) 构建，支持配置主流的大模型接口（如 OpenAI、DeepSeek、智谱等所有兼容 OpenAI 规范的 API 服务）。

## 🚀 快速开始

### 1. 配置环境变量 (可选)
为了避免每次打开应用都手动输入 API 密钥，您可以在项目根目录下复制 `.env.example` 并重命名为 `.env`：

```bash
copy .env.example .env
```

在 `.env` 中填写您的配置：
```env
OPENAI_API_KEY=您的API密钥
OPENAI_API_BASE=https://api.openai.com/v1 # 如果使用 DeepSeek 请改为 https://api.deepseek.com/v1
OPENAI_MODEL_NAME=gpt-3.5-turbo # 或者 deepseek-chat 等
```

---

### 2. 运行命令行版本 (CLI)
如果您想直接在终端与大模型聊天，可以直接运行 `simple_chain.py`：

```bash
.venv\Scripts\python.exe simple_chain.py
```

*若未在 `.env` 中配置 API Key，脚本会引导您在终端中手动临时输入。输入 `exit` 或 `quit` 即可退出。*

---

### 3. 运行网页版聊天机器人 (Streamlit)
这是一个具有精美渐变视觉设计和丰富参数配置的网页端聊天机器人，支持多轮对话记忆、System Prompt 自定义、流式输出以及动态修改密钥。

在根目录下运行以下命令启动它：

```bash
.venv\Scripts\streamlit.exe run app.py
```

启动后，控制台会输出访问地址（通常为 `http://localhost:8501`），浏览器将自动打开该页面。

#### 💡 Web 应用亮点特色：
- **动态配置**：无需重启，直接在左侧边栏输入/更新 API Key、Base URL，选择模型或设置 Temperature 即可即时生效。
- **对话记忆**：前端记录结合 LangChain 的 `MessagesPlaceholder`，让机器人能够理解上下文进行多轮对话。
- **视觉设计**：极具现代感的渐变色 Banner，搭配暗色调设计，给您带来高端的视觉体验。
- **流式响应**：基于 LangChain `stream` API 与 Streamlit 实时渲染，实现丝滑流畅的“打字机”效果。

---

### 4. 浏览器搜索工具函数 (search_tools.py)
如果您需要大模型支持实时联网搜索，可以直接导入我们封装好的搜索工具。项目中提供了以下几种方式：

- **`search_web_free` (首推)**：
  - **特点**：免 API Key，免安装额外库。仅使用环境中已有的 `requests` 和 `BeautifulSoup4` 对公开搜索源进行动态解析。
  - **测试方式**：`.venv\Scripts\python.exe search_tools.py`
- **`search_tavily`**：
  - **特点**：专为大模型优化，检索效果极佳。需要配置 `TAVILY_API_KEY`。
- **`search_duckduckgo_official`** / **`search_serpapi`**：
  - **特点**：LangChain 原生官方组件。分别需要安装 `duckduckgo-search` 库或配置 `SERPAPI_API_KEY`。

#### 💡 如何在 Agent 中使用：
```python
from search_tools import search_web_free
from langchain_openai import ChatOpenAI

# 1. 声明大模型并绑定工具
model = ChatOpenAI(model="gpt-3.5-turbo")
tools = [search_web_free]
model_with_tools = model.bind_tools(tools)

# 2. 调用模型时，大模型会根据需要决定是否触发该工具
# 此时如果用户问“今天的天气怎么样？”或“2026年世界杯在哪举行？”，模型会自动生成工具调用请求
```
