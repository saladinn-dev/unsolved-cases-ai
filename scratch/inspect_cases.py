import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import extract_cases_array, extract_featured_case

content = Path("data.js").read_text(encoding="utf-8")
start, end, full, cases = extract_cases_array(content)
featured = extract_featured_case(content)

print(f"Total cases extracted: {len(cases)}")
print("Featured case:", featured.get("id"), featured.get("en"))
print("Case 0 keys:", list(cases[0].keys()))
print("Case 0 ID:", cases[0].get("id"))
print("Case 0 Title:", cases[0].get("title"))
print("Case 0 EN:", cases[0].get("en"))
print("Case 0 Location:", cases[0].get("location"))
print("Case 0 Year:", cases[0].get("year"))
print("Case 0 Code:", cases[0].get("code"))
print("Case 19 (zodiac) EN:", cases[19].get("en"))
