import requests
from bs4 import BeautifulSoup

def ensure_scheme(url: str) -> str:
    url = url.strip()
    if not url:
        return url
    if not url.startswith(("http://", "https://")):
        return "https://" + url
    return url

def fetch_headlines(url):
    url = ensure_scheme(url)
    headers = {"User-Agent": "news-scraper/1.0 (+https://example.com)"}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        print("Request error:", e)
        return []

    if resp.encoding is None:
        resp.encoding = resp.apparent_encoding

    soup = BeautifulSoup(resp.text, "html.parser")
    tags = soup.find_all(["h1", "h2", "title"])
    titles = []
    seen = set()

    for tag in tags:
        text = tag.get_text(separator=" ", strip=True)
        if not text or len(text) < 3:
            continue
        text = " ".join(text.split())
        normalized = text.lower()
        if normalized not in seen:
            seen.add(normalized)
            titles.append(text)

    return titles

def save_headlines(titles, path="headlines.txt"):
    try:
        with open(path, "w", encoding="utf-8") as f:
            for title in titles:
                f.write(title + "\n")
        print(f"✅ Saved {len(titles)} headlines to '{path}'")
    except OSError as e:
        print("File error:", e)

if __name__ == "__main__":
    url = input("🌐 Enter news page URL (e.g. https://www.bbc.com/news): ").strip()
    if not url:
        print("⚠️ No URL provided. Exiting.")
    else:
        headlines = fetch_headlines(url)
        if headlines:
            save_headlines(headlines)
        else:
            print("⚠️ No headlines found or failed to fetch.")