import json
from pathlib import Path
from src.extract_pan import extract_pan
from src.verify import route_pan

DIR = Path("data/Synthetic_data/pan_cards")
truth = json.loads((DIR / "truth.json").read_text(encoding="utf-8"))

FIELDS = ["name", "father_name", "date_of_birth", "pan_number"]

def same(a, b):
    if isinstance(a, str) and isinstance(b, str):
        return a.strip().lower() == b.strip().lower()
    return a == b

correct = total = manual = 0
pt = ct = 0

for rec in truth["records"]:
    text = (DIR / rec["file"]).read_text(encoding="utf-8")
    r = extract_pan(text)
    pt += r["prompt_tokens"]; ct += r["completion_tokens"]
    print(f"\n== {rec['file']} ({rec['type']})")
    if r["status"] != "ok":
        print("  status:", r["status"], r.get("reason"))
        manual += 1
        total += len(FIELDS)
        continue
    card = r["data"]
    rt = route_pan(card, text)
    if rt["route"] == "manual_review":
        manual += 1
    print("  route:", rt["route"], rt["reasons"])
    for f in FIELDS:
        got = getattr(card, f).value
        exp = rec[f]
        ok = same(got, exp)
        correct += ok
        total += 1
        print(f"  {f}: expected={exp} | got={got} | {'match' if ok else 'MISMATCH'}")

print(f"\nField accuracy: {correct}/{total}")
print(f"Routed to manual_review: {manual}/{len(truth['records'])}")
print(f"Tokens: prompt={pt} completion={ct}")