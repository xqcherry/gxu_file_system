import requests
import urllib3
from bs4 import BeautifulSoup
import config

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
session = requests.Session()
session.verify = False

def login():
    print(f"尝试登录用户: {config.USERNAME} ...")

    try:
        res = session.get(
            config.DOMAIN,
            headers=config.HEADERS,
            timeout=15,
        )
        soup = BeautifulSoup(res.text, "html.parser")

        data = {
            '__VIEWSTATE': soup.find('input', id='__VIEWSTATE')['value'],
            '__VIEWSTATEGENERATOR': soup.find('input', id='__VIEWSTATEGENERATOR')['value']
                                    if soup.find('input',id='__VIEWSTATEGENERATOR') else '',
            'userIdCard': config.USERNAME,
            'userPwd': config.PASSWORD,
            'loginsubmit': '登录'
        }

        res_login = session.post(config.DOMAIN, data=data, headers=config.HEADERS)
        if "userIdCard" not in res_login.text:
            print("登录成功！")
            return True
        return False

    except Exception as e:
        print(f"登录异常: {e}")
        return False

if __name__ == "__main__":
    login()
