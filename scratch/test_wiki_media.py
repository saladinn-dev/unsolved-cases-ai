import requests

headers = {
    "User-Agent": "UnsolvedArchivesResearch/1.0 (historical research non-profit; mail@unsolvedarchives.org)"
}

def get_wiki_images(title):
    url = f"https://en.wikipedia.org/api/rest_v1/page/media-list/{title}"
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            items = data.get("items", [])
            results = []
            for item in items:
                if item.get("type") == "image":
                    srcset = item.get("srcset", [])
                    if srcset:
                        img_url = "https:" + srcset[-1]["src"]
                    else:
                        img_url = "https:" + item.get("title", "")
                    caption = item.get("caption", {}).get("text", "")
                    results.append((item.get("title"), img_url, caption))
            return results
    except Exception as e:
        print(f"Error fetching {title}: {e}")
    return []

if __name__ == "__main__":
    for page in ["Musa_Anter", "Fereydoun_Farrokhzad", "Lead_masks_case", "Chicago_Tylenol_murders"]:
        print(f"=== {page} ===")
        imgs = get_wiki_images(page)
        for name, u, cap in imgs[:4]:
            print(f"- {name}\n  URL: {u}\n  Caption: {cap[:80]}")
