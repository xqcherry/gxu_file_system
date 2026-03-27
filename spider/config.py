import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
dotenv_path = BASE_DIR / ".env"


load_dotenv(dotenv_path=dotenv_path)

# 身份信息
USERNAME = os.getenv("GXU_USERNAME")
PASSWORD = os.getenv("GXU_PASSWORD")

if not USERNAME or not PASSWORD:
    raise ValueError("未在 .env 文件中找到学号或密码，请检查配置！")

# 基础路径
DOMAIN = "https://wjxt.gxu.edu.cn"
BASE_URL = f"{DOMAIN}/Wjxt_UI/"

# 请求头
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
}