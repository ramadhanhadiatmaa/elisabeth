import requests, csv, time
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin

BASE_URL = "https://www.kontan.co.id"
OUT = Path("data/news/kontan.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "gullaa-bot/0.1"}

def fetch_list(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.text

def normalize_url(href: str) -> str:
    """Perbaiki URL yang relatif atau tanpa skema"""
    if href.startswith("//"):
        return "https:" + href
    elif href.startswith("/"):
        return urljoin(BASE_URL, href)
    elif not href.startswith("http"):
        return urljoin(BASE_URL, href)
    return href

def parse_list(html):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for a in soup.select("a[href]"):
        href = normalize_url(a["href"])
        title = a.get_text(strip=True)
        # filter hanya link artikel kontan
        if "kontan.co.id" in href and title and "/news/" in href:
            items.append((title, href))
    return items

def fetch_article(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    title = soup.select_one("h1").get_text(strip=True) if soup.select_one("h1") else ""
    body = "\n".join([p.get_text(strip=True) for p in soup.select("article p")])
    date = soup.select_one("time")["datetime"] if soup.select_one("time") else ""
    return {"title": title, "url": url, "date": date, "body": body}

if __name__ == "__main__":
    start_url = "https://www.kontan.co.id/tag/saham"
    html = fetch_list(start_url)
    items = parse_list(html)

    with OUT.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for title, url in items[:50]:
            try:
                art = fetch_article(url)
                w.writerow([art["date"], art["title"], art["url"], art["body"]])
                print("✅ Saved:", art["title"])
            except Exception as e:
                print("❌ Err", url, e)
            time.sleep(1.5)
