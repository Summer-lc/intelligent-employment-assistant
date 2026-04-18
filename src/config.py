import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # 若未安装 python-dotenv，不影响运行
    pass

env = os.getenv

# DeepSeek 基础配置
DEEPSEEK_API_KEY = env("DEEPSEEK_API_KEY")
DEEPSEEK_MODEL = env("DEEPSEEK_MODEL", "deepseek-chat")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"

