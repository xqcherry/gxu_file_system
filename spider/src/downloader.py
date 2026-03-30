import re
import time
import random
from playwright.sync_api import Page, BrowserContext
from spider.src import config
import login


def download_attachments(page: Page, doc_dir, fid):

    dl_links = page.query_selector_all(
        "a[href*='downloadfile.aspx'], "
        "a[href*='/filezip/uploadfile/'], "
        "a[href*='download.aspx?fn=']"
    )

    for idx, dl_link in enumerate(dl_links):
        try:
            with page.expect_download(timeout=60000) as download_info:
                dl_link.click()
            download = download_info.value

            save_path = doc_dir / f"附件_{idx + 1}_{download.suggested_filename}"
            download.save_as(str(save_path))
            print(f"[OK] ID {fid} 附件已保存: {download.suggested_filename}")
        except Exception:
            pass


def handle_single_item(context: BrowserContext, list_page: Page, index, target_info, current_page):

    try:

        links = list_page.query_selector_all("a[href*='showfile.aspx?id=']")
        if index >= len(links): return list_page

        target_link = links[index]
        href = target_link.get_attribute("href")
        fid = re.search(r'id=(\d+)', href).group(1)

        cat_path = config.DOWNLOAD_DIR / target_info['name']
        cat_path.mkdir(parents=True, exist_ok=True)

        doc_dir = cat_path / fid
        single_html = cat_path / f"{fid}.html"
        if doc_dir.exists() or single_html.exists():
            return list_page

        with context.expect_page() as new_page_info:
            target_link.click()
        detail_page = new_page_info.value
        detail_page.wait_for_load_state("networkidle")

        if "系统维护" in detail_page.content() or "登录" in detail_page.title():
            print(f"[!] 会话失效，正在尝试重新登录并恢复至第 {current_page} 页...")
            detail_page.close()
            list_page.close()

            new_list_page = login.login(context)
            if not new_list_page: return None

            new_list_page.goto(target_info['target_url'])
            for p_idx in range(2, current_page + 1):
                new_list_page.locator(f"a:text-is('{p_idx}')").first.click()
                new_list_page.wait_for_load_state("networkidle")
                time.sleep(1)

            return None

        dl_links = detail_page.query_selector_all(
            "a[href*='downloadfile.aspx'], "
            "a[href*='/filezip/uploadfile/'], "
            "a[href*='download.aspx?fn=']"
        )
        if dl_links:
            doc_dir.mkdir(parents=True, exist_ok=True)
            (doc_dir / f"{fid}.html").write_text(detail_page.content(), encoding="utf-8")
            download_attachments(detail_page, doc_dir, fid)
            print(f"[Folder] ID {fid} (含附件) 已保存至文件夹")
        else:
            single_html.write_text(detail_page.content(), encoding="utf-8")
            print(f"[File] ID {fid} (无附件) 已存为单 HTML")


        detail_page.close()
        time.sleep(random.uniform(0.8, 1.8))
        return list_page

    except Exception as e:
        print(f"[ERR] 处理 ID {index} 时异常: {e}")
        return list_page


def run_category_task(context: BrowserContext, list_page: Page, target_info):

    print(f"\n任务启动: {target_info['name']}")

    if list_page.url != target_info['target_url']:
        list_page.goto(target_info['target_url'])

    current_page = 1
    while True:
        try:
            list_page.wait_for_selector("a[href*='showfile.aspx?id=']", timeout=15000)
        except:
            print(f"第 {current_page} 页未发现记录，可能已结束。")
            break

        items = list_page.query_selector_all("a[href*='showfile.aspx?id=']")
        count = len(items)
        print(f"--- 第 {current_page} 页: 发现 {count} 条记录 ---")

        i = 0
        while i < count:
            result = handle_single_item(context, list_page, i, target_info, current_page)

            if result is None:
                # 触发了重登，此时 context 里的 list_page 已经变了
                list_page = context.pages[-1]
                # 重新获取当前页的 items 数量并重新开始这一页的 i 循环
                items = list_page.query_selector_all("a[href*='showfile.aspx?id=']")
                count = len(items)
                print(f"   [Refreshed] 已恢复会话，重新处理第 {current_page} 页...")
                continue  # 继续当前页的 i 循环

            list_page = result
            i += 1

        next_page = current_page + 1
        next_btn = list_page.locator(f"a:text-is('{next_page}')").first

        if next_btn.count() > 0:
            old_mark = list_page.query_selector("a[href*='showfile.aspx?id=']").inner_text()
            print(f"   >>> 正在跳转至第 {next_page} 页...")
            next_btn.click()

            try:

                list_page.wait_for_function(
                    f"(t) => document.querySelector('a[href*=\"showfile.aspx?id=\"]').innerText !== t",
                    arg=old_mark, timeout=10000
                )
                current_page = next_page
                time.sleep(2)
            except:
                print("翻页后页面未刷新内容，停止爬取。")
                break
        else:
            print(f"分类 [{target_info['name']}] 处理完毕。")
            break