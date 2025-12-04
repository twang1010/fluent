import os
import re
import time
import queue
import threading
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from tqdm import tqdm

# =========================
# 配置
# =========================
START_URL = "https://web.archive.org/web/20170320222329/http://www.avcool.com/photo/"
BASE_DOMAIN = "web.archive.org"

SAVE_DIR = "E:\\gitHub\\ald\\avcool\\beauty"
FAILED_FILE = "failed_links.txt"
VISITED_FILE = "succeed_links.txt"

HEADERS = {"User-Agent": "Mozilla/5.0"}
DELAY = 1.0  # 防封IP
THREAD_NUM = 1  # 并发线程数
MAX_RETRY = 3  # 失败重试次数
RETRY_DELAY = 5  # 秒

# =========================
# 初始化
# =========================
os.makedirs(SAVE_DIR, exist_ok=True)
visited = set()
if os.path.exists(VISITED_FILE):
    with open(VISITED_FILE, "r", encoding="utf-8") as f:
        visited = set(line.strip() for line in f)

visited_lock = threading.Lock()
queue_lock = threading.Lock()
q = queue.Queue()

# =========================
# 文件操作
# =========================
def save_visited(url):
    with visited_lock:
        if url not in visited:
            with open(VISITED_FILE, "a", encoding="utf-8") as f:
                f.write(url + "\n")
            visited.add(url)

def save_failed(url):
    with visited_lock:
        with open(FAILED_FILE, "a", encoding="utf-8") as f:
            f.write(url + "\n")

# =========================
# 文件名安全处理
# =========================
def clean_filename(name):
    name = unquote(name)
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    name = name.strip()
    if not name:
        name = "untitled"
    return name[:80]

def is_internal_link(url):
    return BASE_DOMAIN in urlparse(url).netloc

# =========================
# 下载资源（图片等）
# =========================
def download_file(url, save_path):
    for attempt in range(MAX_RETRY):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            r.encoding = r.apparent_encoding
            r.raise_for_status()
            with open(save_path, "wb") as f:
                f.write(r.content)
            return True
        except:
            time.sleep(RETRY_DELAY)
    save_failed(url)
    return False

# =========================
# 下载单页 + 图片
# =========================
def download_page(url):
    with visited_lock:
        if url in visited:
            return None

    for attempt in range(MAX_RETRY):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            r.encoding = r.apparent_encoding
            r.raise_for_status()
            break
        except:
            time.sleep(RETRY_DELAY)
    else:
        save_failed(url)
        return None

    soup = BeautifulSoup(r.text, "html.parser")
    title = soup.title.text if soup.title else url.split("/")[-1]
    folder_name = clean_filename(title)
    page_dir = os.path.join(SAVE_DIR, folder_name)
    os.makedirs(page_dir, exist_ok=True)

    # 下载图片
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        full_url = urljoin(url, src)
        filename = clean_filename(os.path.basename(full_url.split("?")[0]))
        save_path = os.path.join(page_dir, filename)
        if not os.path.exists(save_path):
            download_file(full_url, save_path)
        img["src"] = filename

    # 保存HTML
    html_path = os.path.join(page_dir, "page.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(soup.prettify())

    save_visited(url)
    time.sleep(DELAY)
    return soup

# =========================
# 提取内部链接
# =========================
def extract_links(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.encoding = r.apparent_encoding
        r.raise_for_status()
    except:
        save_failed(url)
        return []

    soup = BeautifulSoup(r.text, "html.parser")
    links = set()
    for a in soup.find_all("a"):
        href = a.get("href")
        if not href:
            continue
        full_url = urljoin(url, href).split("#")[0]
        if is_internal_link(full_url):
            links.add(full_url)
    return list(links)

# =========================
# 爬虫线程函数
# =========================
def worker():
    while True:
        try:
            url = q.get(timeout=10)
        except queue.Empty:
            break
        soup = download_page(url)
        if soup:
            links = extract_links(url)
            with queue_lock:
                for link in links:
                    if link not in visited:
                        q.put(link)
        q.task_done()

# =========================
# 处理 failed_links.txt
# =========================
def retry_failed_links():
    if not os.path.exists(FAILED_FILE):
        return
    with open(FAILED_FILE, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]
    if not urls:
        return

    print(f"🔄 Retrying {len(urls)} failed URLs...")
    # 清空原来的失败文件
    open(FAILED_FILE, "w", encoding="utf-8").close()
    with queue_lock:
        for url in urls:
            if url not in visited:
                q.put(url)

# =========================
# 启动爬虫
# =========================
def start_crawl():
    # 初始队列
    initial_links = extract_links(START_URL)
    with queue_lock:
        for link in initial_links:
            if link not in visited:
                q.put(link)
    if START_URL not in visited:
        q.put(START_URL)

    # 多线程爬取
    threads = []
    for _ in range(THREAD_NUM):
        t = threading.Thread(target=worker)
        t.start()
        threads.append(t)
    q.join()
    for t in threads:
        t.join()

    # 重试失败链接
    retry_failed_links()
    if not q.empty():
        print("🔁 Retrying failed links with threads...")
        threads = []
        for _ in range(THREAD_NUM):
            t = threading.Thread(target=worker)
            t.start()
            threads.append(t)
        q.join()
        for t in threads:
            t.join()

if __name__ == "__main__":
    print("✅ Multi-threaded Spider with Retry Started")
    start_crawl()
    print("✅ All Done")
