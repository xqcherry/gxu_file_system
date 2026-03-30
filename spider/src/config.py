import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
BASE_DIR = Path(__file__).resolve().parent.parent
dotenv_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=dotenv_path)

DOWNLOAD_DIR = ROOT_DIR / "gxu_files"
TASKS_JSON = BASE_DIR / "tasks.json"
AUTH_FILE = BASE_DIR / "auth_state.json"

DOMAIN = "https://wjxt.gxu.edu.cn"
USER_ID = os.getenv("GXU_USERNAME")
USER_PWD = os.getenv("GXU_PASSWORD")

if not USER_ID or not USER_PWD:
    raise ValueError("未在 .env 文件中找到学号或密码，请检查配置！")

HEADLESS = False
TIMEOUT = 30000

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)