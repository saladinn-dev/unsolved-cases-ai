import requests
import json

headers = {
    "User-Agent": "UnsolvedArchivesResearch/1.0 (historical research; contact@unsolvedarchives.org)"
}

def get_page_image_info(page_title):
    url = f"https://en.wikipedia.org/api/rest_v1/page/media-list/{page_title}"
    try:
        r = requests.get(url, headers=headers, timeout=8)
        if r.status_code == 200:
            items = r.json().get("items", [])
            imgs = []
            for it in items:
                if it.get("type") == "image":
                    title = it.get("title", "")
                    # Extract original or large srcset
                    src = None
                    srcset = it.get("srcset", [])
                    if srcset:
                        src = "https:" + srcset[-1]["src"]
                    caption = it.get("caption", {}).get("text", "")
                    imgs.append({"title": title, "src": src, "caption": caption})
            return imgs
    except Exception as e:
        print(f"Error {page_title}: {e}")
    return []

queries = [
    "Villisca_axe_murders",
    "Flannan_Isles_Lighthouse",
    "Percy_Fawcett",
    "Sodder_children_disappearance",
    "Keddie_murders",
    "Max_Headroom_signal_hijacking",
    "The_Hum",
    "Boy_in_the_Box_(Philadelphia)",
    "Kaspar_Hauser",
    "Glico_Morinaga_case",
    "Disappearance_of_the_Beaumont_children",
    "Ourang_Medan",
    "Oak_Island_mystery",
    "Tamam_Shud_case",
    "Isdal_Woman",
    "Voynich_manuscript",
    "Zodiac_Killer",
    "Black_Dahlia"
]

results = {}
for q in queries:
    imgs = get_page_image_info(q)
    print(f"=== {q} ({len(imgs)} images) ===")
    results[q] = imgs[:4]
    for img in imgs[:3]:
        print(f"  - {img['title']}: {img['src']}")

with open("scratch/resolved_media_list.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("Saved to scratch/resolved_media_list.json")
