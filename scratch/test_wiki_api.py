import requests

headers = {
    "User-Agent": "UnsolvedArchivesResearch/1.0 (test@unsolvedarchives.org)"
}

def get_page_images(title):
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": title,
        "generator": "images",
        "gimlimit": "15",
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "format": "json"
    }
    r = requests.get(url, params=params, headers=headers, timeout=10)
    data = r.json()
    pages = data.get("query", {}).get("pages", {})
    results = []
    for pid, pdata in pages.items():
        infos = pdata.get("imageinfo", [])
        if infos:
            mime = infos[0].get("mime", "")
            if mime.startswith("image/") and not mime.endswith("svg+xml"):
                results.append((pdata.get("title"), infos[0].get("url")))
    return results

print("Dyatlov Pass incident images:")
for name, url in get_page_images("Dyatlov Pass incident"):
    print(" ", name, url)

print("\nJack the Ripper images:")
for name, url in get_page_images("Jack the Ripper"):
    print(" ", name, url)
