import re
from pathlib import Path

backup = Path("backups/data_backup_before_backfill.js").read_text(encoding="utf-8")
current = Path("data.js").read_text(encoding="utf-8")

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
        
        title = (re.search(r"\btitle:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        lat = (re.search(r"\blat:\s*([-\d.]+)", chunk) or [None, ""])[1]
        lng = (re.search(r"\blng:\s*([-\d.]+)", chunk) or [None, ""])[1]
        syn = (re.search(r"\bsynopsis:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        desc = (re.search(r"\bdescription:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        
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
            "desc": desc,
            "has_suspect": has_suspect,
            "has_scene": has_scene,
            "has_audio": has_audio,
            "has_sub": has_sub
        })
    return cases

b_cases = parse_cases(backup)
c_cases = parse_cases(current)

print(f"Backup cases count: {len(b_cases)}")
print(f"Current cases count: {len(c_cases)}")

assert len(b_cases) == 33
assert len(c_cases) == 33

for i in range(33):
    bc = b_cases[i]
    cc = c_cases[i]
    assert bc["id"] == cc["id"], f"ID mismatch at {i}: {bc['id']} vs {cc['id']}"
    assert bc["title"] == cc["title"], f"Title mismatch at {i}: {bc['title']} vs {cc['title']}"
    assert bc["lat"] == cc["lat"], f"Lat mismatch at {i}: {bc['lat']} vs {cc['lat']}"
    assert bc["lng"] == cc["lng"], f"Lng mismatch at {i}: {bc['lng']} vs {cc['lng']}"
    assert bc["syn"] == cc["syn"], f"Synopsis mismatch at {i}: {bc['syn']} vs {cc['syn']}"
    assert bc["desc"] == cc["desc"], f"Description mismatch at {i}"
    assert cc["has_suspect"], f"Missing suspect_image_url in {cc['id']}"
    assert cc["has_scene"], f"Missing scene_image_url in {cc['id']}"
    assert cc["has_audio"], f"Missing police_audio in {cc['id']}"
    assert cc["has_sub"], f"Missing police_audio_subtitle in {cc['id']}"

print("ALL ASSERTIONS PASSED! data.js has been perfectly backfilled with 100% preservation.")
