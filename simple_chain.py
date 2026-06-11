import os
import sys
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI


def main():
    # 1. 加载环境变量
    # 默认从当前目录的 .env 文件加载
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    model_name = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")

    print("=" * 60)
    print("      LangChain CLI 极简对话链演示")
    print("=" * 60)

    # 2. 检查 API Key
    if not api_key:
        print("\n[错误] 未检测到 OPENAI_API_KEY 环境变量！")
        print("请按照以下步骤操作：")
        print("1. 确保当前目录下存在 .env 文件（可以复制自 .env.example）。")
        print("2. 在 .env 文件中填入您的 API Key：OPENAI_API_KEY=your_key")
        print("3. 或者直接在终端设置环境变量，然后再运行此脚本。")
        print("\n或者您可以在下方输入您的 API Key（不会保存到文件）：")
        api_key = input("请输入 API Key (直接回车退出): ").strip()
        if not api_key:
            print("退出程序。")
            sys.exit(1)

    # 3. 初始化 LLM
    try:
        model = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=api_base,
            temperature=0.7
        )
    except Exception as e:
        print(f"\n[初始化失败] 无法创建 ChatOpenAI 实例。错误信息: {e}")
        sys.exit(1)

    # 4. 创建提示词模板
    # 设定一个有性格的助手角色
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个非常聪明、风趣、善于用简洁语言解释复杂概念的 AI 助手。"),
        ("user", "{question}")
    ])

    # 5. 使用 LangChain 表达式语言 (LCEL) 链式连接
    # 结构: Prompt -> LLM -> OutputParser
    parser = StrOutputParser()
    chain = prompt | model | parser

    print(f"\n[系统已连接] 模型: {model_name}")
    print(f"[API 接口] {api_base}")
    print("提示: 输入 'exit' 或 'quit' 可以退出对话。")
    print("-" * 60)

    while True:
        try:
            question = input("\n您问: ").strip()
            if not question:
                continue
            if question.lower() in ['exit', 'quit']:
                print("再见！")
                break

            print("AI 答: ", end="", flush=True)

            # 使用流式渲染 (Streaming) 获得丝滑的打字机体验
            for chunk in chain.stream({"question": question}):
                print(chunk, end="", flush=True)
            print()

        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"\n[发生错误] 调用大模型失败: {e}")
            print("请检查您的 API Key、API Base 地址以及网络连接是否正确。")


if __name__ == "__main__":
    main()
