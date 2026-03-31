import re
from bs4 import BeautifulSoup
import html2text
from datetime import date


def parse_html(html_content, category):

    soup = BeautifulSoup(html_content, 'lxml')

    # 1. 提取标题
    title = soup.title.string.strip() if soup.title else "无标题"
    if "广西大学文件管理系统" in title or not title:
        title_el = soup.find('b')
        title = title_el.get_text(strip=True) if title_el else title

    # 2. 提取日期
    publish_date = None
    date_tag = soup.find('st1:chsdate')
    if date_tag:
        try:
            publish_date = date(int(date_tag.get('year')), int(date_tag.get('month')), int(date_tag.get('day')))
        except: pass
    if not publish_date:
        date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', soup.get_text())
        if date_match:
            publish_date = date(int(date_match.group(1)), int(date_match.group(2)), int(date_match.group(3)))

    # 3. 正文清洗
    main_table = soup.find('center')
    content_md, content_text = "", ""
    if main_table:
        for noise in main_table.find_all(["script", "style", "input", "noscript", "iframe"]):
            noise.decompose()
        for div in main_table.find_all("div", class_="Noprn"):
            div.decompose()
        h = html2text.HTML2Text()
        h.body_width = 0
        h.ignore_images = True
        actual_content = main_table.find('table')
        target = actual_content if actual_content else main_table

        content_md = h.handle(str(target))
        content_text = target.get_text(separator=' ', strip=True)

    return {
        "title": title,
        "publish_date": publish_date,
        "category": category,
        "content_md": content_md,
        "content_text": content_text
    }
