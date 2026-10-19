import requests
import json
import time

headers = {
    "User-Agent": "UnsolvedArchivesResearch/1.0 (contact@unsolvedarchives.org)"
}

def get_commons_file_url(filename):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "titles": f"File:{filename}",
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "format": "json"
    }
    try:
        r = requests.get(url, params=params, headers=headers, timeout=5)
        pages = r.json().get("query", {}).get("pages", {})
        for pid, pdata in pages.items():
            if int(pid) > 0:
                infos = pdata.get("imageinfo", [])
                if infos:
                    return infos[0].get("url")
    except Exception as e:
        print(f"Error {filename}: {e}")
    return None

def search_commons_exact(query):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": "6", # File:
        "srlimit": "5",
        "format": "json"
    }
    try:
        r = requests.get(url, params=params, headers=headers, timeout=5)
        results = r.json().get("query", {}).get("search", [])
        files = []
        for res in results:
            title = res["title"].replace("File:", "")
            furl = get_commons_file_url(title)
            if furl:
                files.append((title, furl))
        return files
    except Exception as e:
        print(f"Search error {query}: {e}")
        return []

needed = [
    ("Musa Anter", "Musa Anter"),
    ("Diyarbakir walls", "Diyarbakir city walls"),
    ("Niteroi", "Niteroi Brazil"),
    ("Plumas National Forest", "Plumas National Forest"),
    ("Mato Grosso", "Mato Grosso jungle"),
    ("WTTW Chicago", "WTTW Chicago"),
    ("Taos Pueblo", "Taos Pueblo New Mexico"),
    ("Glico Morinaga", "Glico Morinaga")
]

for tag, q in needed:
    print(f"=== {tag} ===")
    matches = search_commons_exact(q)
    for title, u in matches[:2]:
        print(f"  {title} -> {u}")
    time.sleep(0.5)
