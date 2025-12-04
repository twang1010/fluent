import os
import re
import time
import json
import queue
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from tqdm import tqdm

# =========================
# ✅ 基础配置
# =========================
START_URL = "https://web.archive.org/web/20170320222329/http://www.avcool.com/photo/"
BASE_DOMAIN = "web.archive.org"

SAVE_DIR = "E:\\gitHub\\ald\\avcool\\beauty"
FAILED_FILE = "failed_links.txt"
VISITED_FILE = "succeed_links.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

DELAY = 1.5  # 防封IP，单位秒

# =========================
# ✅ 初始化
# =========================
os.makedirs(SAVE_DIR, exist_ok=True)

visited = set()
if os.path.exists(VISITED_FILE):
    with open(VISITED_FILE, "r", encoding="utf-8") as f:
        visited = set(line.strip() for line in f)

def save_visited(url):
    with open(VISITED_FILE, "a", encoding="utf-8") as f:
        f.write(url + "\n")

def save_failed(url):
    with open(FAILED_FILE, "a", encoding="utf-8") as f:
        f.write(url + "\n")

def clean_filename(name):
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    return name.strip()[:80]

def is_internal_link(url):
    return BASE_DOMAIN in urlparse(url).netloc

# =========================
# ✅ 下载资源（图片等）
# =========================
def download_file(url, save_path):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.encoding = r.apparent_encoding

        r.raise_for_status()
        with open(save_path, "wb") as f:
            f.write(r.content)
        return True
    except:
        save_failed(url)
        return False

# =========================
# ✅ 下载并保存“单个页面+图片”
# =========================
def download_page(url):
    if url in visited:
        return

    print("Downloading:", url)

    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
    except:
        save_failed(url)
        return

    soup = BeautifulSoup(r.text, "html.parser")

    title = soup.title.text if soup.title else url.split("/")[-1]
    folder_name = clean_filename(title)
    page_dir = os.path.join(SAVE_DIR, folder_name)
    os.makedirs(page_dir, exist_ok=True)

    # ✅ 下载图片
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue

        full_url = urljoin(url, src)
        filename = os.path.basename(full_url.split("?")[0])
        if not filename:
            continue

        save_path = os.path.join(page_dir, filename)

        if not os.path.exists(save_path):
            download_file(full_url, save_path)

        img["src"] = filename

    # ✅ 保存HTML
    html_path = os.path.join(page_dir, "page.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(soup.prettify())

    save_visited(url)
    time.sleep(DELAY)

    return soup
# =================================
# ✅ 返回 soup 用于继续解析新链接
# ================================
def extract_links_to_queue(url):
    q = queue.Queue()
    seen = set()   # ✅ 用于去重

    print("Fetching:", url)

    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()
    except Exception as e:
        print("Request failed:", e)
        return q

    soup = BeautifulSoup(r.text, "html.parser")

    for a in soup.find_all("a"):
        href = a.get("href")
        if not href:
            continue

        full_url = urljoin(url, href)
        full_url = full_url.split("#")[0]  # 去掉锚点

        if full_url not in seen:
            seen.add(full_url)
            q.put(full_url)   # ✅ 放入队列

    print("✅ Total links in queue:", q.qsize())
    return q

# =========================
# ✅ 主爬虫 — 全链接遍历（BFS）
# =========================
def start_crawl():
    q = extract_links_to_queue(START_URL)

    while not q.empty():
        current_url = q.get()

        if current_url in visited:
            continue

        soup = download_page(current_url)
        if not soup:
            continue

        # ✅ 提取该页面中的“全部内部链接”
        for link in soup.find_all("a"):
            href = link.get("href")
            if not href:
                continue

            full_url = urljoin(current_url, href)
            full_url = full_url.split("#")[0]  # 去掉锚点

            if is_internal_link(full_url):
                if full_url not in visited:
                    q.put(full_url)

# =========================
# ✅ 启动
# =========================
if __name__ == "__main__":
    print("✅ Wenxuecity Full Link Spider Started")
    start_crawl()
    print("✅ All Done")