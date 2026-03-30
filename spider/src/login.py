from playwright.sync_api import BrowserContext
from spider.src import config


def login(context: BrowserContext):

    page = context.new_page()
    print(f"[Auth] 正在登录系统...")

    try:
        page.goto(f"{config.DOMAIN}/default.aspx")
        page.fill("#userIdCard", config.USER_ID)
        page.fill("#userPwd", config.USER_PWD)

        # 点击并等待 URL 跳转到主界面
        with page.expect_navigation(url="**/Wjxt_UI/**", timeout=config.TIMEOUT):
            page.click("#loginsubmit")

        print("登录成功")
        context.storage_state(path=str(config.AUTH_FILE))
        return page
    except Exception as e:
        print(f"登录失败: {e}")
        return None