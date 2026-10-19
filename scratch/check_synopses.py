import re
from pathlib import Path

content = Path("data.js").read_text(encoding="utf-8")
cases_match = re.search(r"const\s+CASES\s*=\s*\[", content)
cases_text = content[cases_match.start():]
pattern = re.compile(r"\{\s*id:\s*['\"]([^'\"]+)['\"]")
matches = list(pattern.finditer(cases_text))

for i, m in enumerate(matches):
    start = m.start()
    cid = m.group(1)
    next_start = matches[i+1].start() if i + 1 < len(matches) else cases_text.rfind("]")
    chunk = cases_text[start:next_start]
    
    title = (re.search(r"title:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    syn = (re.search(r"synopsis:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
    
    # Split synopsis into sentences
    sentences = [s.strip() for s in re.split(r"[.!?۔،]", syn) if len(s.strip()) > 5]
    print(f"#{i+1:02d} [{cid}]")
    print(f"    Title: {title}")
    print(f"    Sentences: {len(sentences)} | Words: {len(syn.split())}")
    print(f"    Synopsis: {syn[:100]}...")
