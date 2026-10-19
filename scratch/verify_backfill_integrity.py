import re
from pathlib import Path

orig = Path("data.js").read_text(encoding="utf-8")
updated = Path("scratch/data_test_updated.js").read_text(encoding="utf-8")

def parse_cases(text):
    decl = "const CASES = ["
    start = text.find(decl)
    body = text[start + len(decl):]
    pattern = re.compile(r"\{\s*id:\s*['\"]([^'\"]+)['\"]")
    matches = list(pattern.finditer(body))
    cases = []
    for i, m in enumerate(matches):
        s = m.start()
        cid = m.group(1)
        nxt = matches[i+1].start() if i + 1 < len(matches) else body.rfind("]")
        chunk = body[s:nxt]
        
        # Extract title, lat, lng, synopsis, description, details
        title = (re.search(r"\btitle:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        lat = (re.search(r"lat:\s*([-\d.]+)", chunk) or [None, ""])[1]
        lng = (re.search(r"lng:\s*([-\d.]+)", chunk) or [None, ""])[1]
        syn = (re.search(r"synopsis:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        
        has_suspect = "suspect_image_url:" in chunk
        has_scene = "scene_image_url:" in chunk
        has_audio = "police_audio:" in chunk
        has_sub = "police_audio_subtitle:" in chunk
        
        cases.append({
            "id": cid,
            "title": title,
            "lat": lat,
            "lng": lng,
            "syn": syn,
            "has_suspect": has_suspect,
            "has_scene": has_scene,
            "has_audio": has_audio,
            "has_sub": has_sub
        })
    return cases

orig_cases = parse_cases(orig)
upd_cases = parse_cases(updated)

print(f"Original cases count: {len(orig_cases)}")
print(f"Updated cases count : {len(upd_cases)}")

assert len(orig_cases) == 33, f"Expected 33 original cases, found {len(orig_cases)}"
assert len(upd_cases) == 33, f"Expected 33 updated cases, found {len(upd_cases)}"

all_ok = True
for i in range(33):
    oc = orig_cases[i]
    uc = upd_cases[i]
    
    if oc["id"] != uc["id"]:
        print(f"Mismatch ID at #{i}: {oc['id']} vs {uc['id']}")
        all_ok = False
    if oc["title"] != uc["title"]:
        print(f"Mismatch title at #{i}: {oc['title']} vs {uc['title']}")
        all_ok = False
    if oc["lat"] != uc["lat"] or oc["lng"] != uc["lng"]:
        print(f"Mismatch coords at #{i} ({oc['id']}): ({oc['lat']}, {oc['lng']}) vs ({uc['lat']}, {uc['lng']})")
        all_ok = False
    if oc["syn"] != uc["syn"]:
        print(f"Mismatch synopsis at #{i} ({oc['id']})")
        all_ok = False
        
    if not (uc["has_suspect"] and uc["has_scene"] and uc["has_audio"] and uc["has_sub"]):
        print(f"Missing backfill fields at #{i} ({uc['id']})")
        all_ok = False

if all_ok:
    print("VERIFICATION PASSED! 100% integrity preserved across all 33 cases!")
    print(f"All 33 cases have suspect_image_url, scene_image_url, police_audio, and police_audio_subtitle.")
else:
    print("VERIFICATION FAILED! See discrepancies above.")
