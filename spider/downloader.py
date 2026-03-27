import os, re, time, random, urllib3
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from spider import config
from spider.login import session

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class GXUDownloader:
    def __init__(self):
        self.session = session
        self.base_url = config.BASE_URL
        self.headers = config.HEADERS


    def _download_file(self, url, save_path, referer):
        if os.path.exists(save_path):
            return True
        try:
            with self.session.get(url, headers={'Referer': referer}, stream=True, timeout=30) as r:
                if r.status_code == 200:
                    with open(save_path, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            f.write(chunk)
                    return True
        except Exception as e:
            print(f"下载失败: {e}")
        return False


    def process_detail(self, file_id, folder_path, list_url):

        url = f"{self.base_url}showfile.aspx?id={file_id}"

        try:
            resp = self.session.get(url, headers={'Referer': list_url}, timeout=15)
            resp.encoding = 'gbk'

            if "登录" in resp.text or "过期" in resp.text:
                return "RELOGIN"

            soup = BeautifulSoup(resp.text, 'html.parser')
            title_tag = soup.find('span', id='lblTitle')
            title_text = title_tag.get_text().strip() if title_tag else f"Doc_{file_id}"

            # 创建目录
            safe_title = re.sub(r'[\\/:*?"<>|]', '_', title_text)[:50]
            doc_dir = os.path.join(folder_path, f"{safe_title}_{file_id}")
            os.makedirs(doc_dir, exist_ok=True)

            # 保存正文
            html_path = os.path.join(doc_dir, f"content_{file_id}.html")
            if not os.path.exists(html_path):
                with open(html_path, "wb") as f:
                    f.write(resp.content)
                print(f"正文: {file_id}")

            # 附件处理
            links = soup.find_all('a', href=re.compile(r'downloadfile\.aspx|/filezip/uploadfile/'))
            for idx, link in enumerate(links):
                file_href = link.get('href')
                raw_name = link.get('download') or file_href.split('/')[-1]
                full_url = urljoin(config.DOMAIN, file_href)
                save_path = os.path.join(doc_dir, f"附件_{idx + 1}_{raw_name}")

                if self._download_file(full_url, save_path, url):
                    if not os.path.exists(save_path):
                        print(f"      [OK] 附件: {raw_name}")
                time.sleep(random.uniform(0.5, 1.0))
            return "SUCCESS"
        except Exception as e:
            print(f"[ERR] {file_id}: {e}")
            return "ERROR"


    def fetch_list_page(self, list_url, post_data=None):
        if post_data:
            resp = self.session.post(list_url, data=post_data, headers=self.headers)
        else:
            resp = self.session.get(list_url, headers=self.headers)
        resp.encoding = 'gbk'
        return resp