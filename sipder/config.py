import os
from dotenv import load_dotenv


load_dotenv()

# 身份信息
USERNAME = os.getenv("GXU_USERNAME")
PASSWORD = os.getenv("GXU_PASSWORD")

if not USERNAME or not PASSWORD:
    raise ValueError("未在 .env 文件中找到学号或密码，请检查配置！")

# 基础路径
DOMAIN = "https://wjxt.gxu.edu.cn"
BASE_URL = f"{DOMAIN}/Wjxt_UI/"
LOGIN_URL = f"{DOMAIN}/login.aspx"

# 请求头
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,state/apng,*/*;q=0.8',
}