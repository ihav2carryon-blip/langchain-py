import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, quote
from dotenv import load_dotenv
from langchain_core.tools import tool

# 加载环境变量
load_dotenv()


# ==========================================
# 1. 自定义免 Key、免额外依赖网页搜索工具 (推荐)
# ==========================================
@tool
def search_web_free(query: str) -> str:
    """
    通过底层网页请求进行即时的免费网络搜索。
    适合查询时效性消息、新闻或一般事实，不需要任何 API 密钥或额外安装库。
    
    参数:
    - query: 需要搜索的关键词或句子
    
    返回:
    - 格式化后的网页搜索结果列表（包含标题、摘要及链接）
    """
    url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return f"搜索请求失败，HTTP 状态码: {response.status_code}"

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        # 解析 DuckDuckGo HTML 版结果的 DOM 结构
        result_divs = soup.find_all("div", class_="result__body")
        for div in result_divs[:4]:  # 获取前4条最相关结果
            title_a = div.find("a", class_="result__url")
            snippet_span = div.find("a", class_="result__snippet")

            if title_a and snippet_span:
                title = title_a.get_text(strip=True)
                link = title_a.get("href", "")
                snippet = snippet_span.get_text(strip=True)

                # 提取 DuckDuckGo 跳转链接中的真实目标 URL
                if "uddg=" in link:
                    parsed = urlparse(link)
                    query_params = parse_qs(parsed.query)
                    if "uddg" in query_params:
                        link = query_params["uddg"][0]

                results.append(f"【标题】: {title}\n【摘要】: {snippet}\n【链接】: {link}\n")

        if not results:
            return "未找到相关搜索结果，建议更换关键词重新检索。"

        return "\n".join(results)
    except Exception as e:
        return f"网页搜索接口发生错误: {e}"


# ==========================================
# 2. LangChain 原生 DuckDuckGo 封装工具
# ==========================================
@tool
def search_duckduckgo_official(query: str) -> str:
    """
    使用 LangChain 官方集成的 DuckDuckGo 组件进行网络检索。
    注意：此工具需要额外的 'duckduckgo-search' 包（运行 pip install -U duckduckgo-search 即可）。
    
    参数:
    - query: 需要搜索的查询句
    """
    try:
        from langchain_community.tools import DuckDuckGoSearchRun
        from langchain_community.utilities import DuckDuckGoSearchAPIWrapper

        wrapper = DuckDuckGoSearchAPIWrapper(time_limit=10, max_results=4)
        search = DuckDuckGoSearchRun(api_wrapper=wrapper)
        return search.run(query)
    except Exception as e:
        return (f"LangChain DuckDuckGo 运行失败: {e}\n"
                f"建议提示：您可以在终端运行 'pip install -U duckduckgo-search' 安装支持库，"
                f"或者使用我们内置的免依赖搜索工具 'search_web_free'。")


# ==========================================
# 3. 专业 AI 搜索引擎 Tavily 搜索工具
# ==========================================
@tool
def search_tavily(query: str) -> str:
    """
    使用 Tavily AI 搜索引擎进行精准网络检索。能提供高质量的内容摘要，专为大模型检索调优。
    注意：需要配置 TAVILY_API_KEY 环境变量（可在 https://tavily.com 免费申请）。
    
    参数:
    - query: 需要搜索的查询句
    """
    tavily_api_key = os.getenv("TAVILY_API_KEY")
    if not tavily_api_key:
        return "错误: 未配置 TAVILY_API_KEY 环境变量。请前往 https://tavily.com 免费注册获取，并写入您的 .env 文件中。"

    try:
        from langchain_community.tools.tavily_search import TavilySearchResults

        tavily_tool = TavilySearchResults(max_results=3)
        results = tavily_tool.invoke({"query": query})

        formatted_results = []
        for doc in results:
            content = doc.get("content", "")
            url = doc.get("url", "")
            formatted_results.append(f"内容: {content}\n来源链接: {url}\n")

        return "\n".join(formatted_results) if formatted_results else "未找到相关结果。"
    except ImportError:
        return "错误: 缺少 'tavily-python' 包。请在终端运行 'pip install tavily-python'。"
    except Exception as e:
        return f"Tavily 搜索出错: {e}"


# ==========================================
# 4. 本地直接测试脚本
# ==========================================
if __name__ == "__main__":
    import sys

    # 强制控制台输出为 UTF-8 编码，防止 Windows 终端打印中文乱码
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 60)
    print("            LangChain 搜索工具本地测试")
    print("=" * 60)

    test_query = "2026年世界杯举办地点"

    # 测试自定义的免费网页搜索
    print(f"\n[测试 1] 正在测试 [自定义免 Key 网页搜索] (search_web_free)...")
    print(f"搜索词: '{test_query}'")
    print("-" * 40)
    free_res = search_web_free.invoke({"query": test_query})
    print(free_res)
    print("-" * 40)

    # 提示 Agent 的绑定方法
    print("\n提示：您可以直接将这些 @tool 工具绑定到您的大模型 Agent 中。")
    print("绑定示例：")
    print("    from search_tools import search_web_free")
    print("    tools = [search_web_free]")
    print("    llm_with_tools = model.bind_tools(tools)")
    print("=" * 60)
