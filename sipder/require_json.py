import requests, re, json
import urllib
from bs4 import BeautifulSoup

# cookies在登录面就能拿到，此脚本只需运行一次
session = requests.Session()
session.cookies.set('ASP.NET_SessionId', 'xmyf5fy1gmmtnwdqazsfgebi')

BASE_URL = "https://wjxt.gxu.edu.cn/Wjxt_UI/"

def get_mapping():
    url = f"{BASE_URL}WebUI.aspx?id=4"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...',
        'Referer': f'{BASE_URL}default.aspx'
    }

    try:
        resp = session.get(url, headers=headers, timeout=10)
        resp.encoding = 'gbk'

        if "login.aspx" in resp.url.lower():
            print("警告：Cookie 已失效，抓取到的是登录页面！")
            return

        soup = BeautifulSoup(resp.text, 'html.parser')
        cat_map = {}

        links = soup.find_all('a', href=re.compile(r'id=\d+'))

        for link in links:
            name = link.text.strip()
            href = link.get('href')
            match = re.search(r'id=(\d+)', href)

            if match and name and not name.isdigit():
                cid = match.group(1)
                tn_param = urllib.parse.quote(name, encoding='gbk')

                full_list_url = f"{BASE_URL}Right.aspx?id={cid}&type=0&tn={tn_param}"

                cat_map[cid] = {
                    "name": name,
                    "target_url": full_list_url
                }

        with open('tasks.json', 'w', encoding='utf-8') as f:
            json.dump(cat_map, f, ensure_ascii=False, indent=4)

        print(f"扫描完成！共发现 {len(cat_map)} 个有效分类。")
        print(f"任务清单已保存至: tasks.json")

    except Exception as e:
        print(f"❌ 发生错误: {e}")


if __name__ == "__main__":
    get_mapping()