import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def verify_url(url):
    if not url:
        return False, "Empty URL"
    try:
        r = requests.head(url, headers=headers, timeout=5, allow_redirects=True)
        if r.status_code == 200:
            ctype = r.headers.get("Content-Type", "")
            return True, f"OK ({ctype})"
        # If HEAD fails or gives 403, try GET range
        r = requests.get(url, headers=headers, timeout=5, stream=True)
        if r.status_code in (200, 206):
            ctype = r.headers.get("Content-Type", "")
            return True, f"GET OK ({ctype})"
        return False, f"Status {r.status_code}"
    except Exception as e:
        return False, str(e)

def search_commons(query, limit=3):
    url = f"https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime"
    }
    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        results = []
        for pid, pdata in pages.items():
            infos = pdata.get("imageinfo", [])
            if infos:
                results.append({
                    "title": pdata.get("title"),
                    "url": infos[0].get("url"),
                    "mime": infos[0].get("mime")
                })
        return results
    except Exception as e:
        print(f"Commons search error for '{query}': {e}")
        return []

if __name__ == "__main__":
    test_queries = [
        "Musa Anter",
        "Diyarbakir Seyrantepe",
        "Fereydoun Farrokhzad",
        "Lead masks of Vintem Hill",
        "Chicago Tylenol murders"
    ]
    for q in test_queries:
        res = search_commons(q, 2)
        print(f"=== Query: {q} ===")
        for r in res:
            valid, msg = verify_url(r["url"])
            print(f"  {r['title']}: {r['url']} -> {msg}")
