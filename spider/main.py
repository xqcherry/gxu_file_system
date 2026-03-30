import json
from playwright.sync_api import sync_playwright
import config

from login import login
from downloader import run_category_task


def main():
    with open('tasks.json', 'r', encoding='utf-8') as f:
        tasks = json.load(f)

    target = tasks.get("13")
    if not target: return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=config.HEADLESS)
        context = browser.new_context(accept_downloads=True)

        list_page = login(context)
        if list_page:
            run_category_task(context, list_page, target)

        browser.close()


if __name__ == "__main__":
    main()