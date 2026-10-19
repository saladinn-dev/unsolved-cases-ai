import re
from pathlib import Path

content = Path("data.js").read_text(encoding="utf-8")
cases_match = re.search(r"const\s+CASES\s*=\s*\[", content)
cases_text = content[cases_match.start():]
pattern = re.compile(r"\{\s*id:\s*['\"]([^'\"]+)['\"]")
matches = list(pattern.finditer(cases_text))

print(f"Total cases: {len(matches)}")
for i, m in enumerate(matches):
    start = m.start()
    cid = m.group(1)
    next_start = matches[i+1].start() if i + 1 < len(matches) else cases_text.rfind("]")
    chunk = cases_text[start:next_start]
    
    en = (re.search(r"en:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    title = (re.search(r"title:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    loc = (re.search(r"location:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    img = (re.search(r"img:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    evidence = (re.search(r"evidenceImage:\s*['\"]?([^'\",\s]+)['\"]?", chunk) or [None, ""])[1]
    sources = re.findall(r"url[\"']?\s*:\s*[\"']([^\"']+)[\"']", chunk)
    
    print(f"#{i+1:02d} | ID: {cid} | EN: {en}")
    print(f"     Title: {title}")
    print(f"     Location: {loc}")
    print(f"     Existing img: {img} | evidenceImage: {evidence}")
    print(f"     Sources: {sources[:2]}")
