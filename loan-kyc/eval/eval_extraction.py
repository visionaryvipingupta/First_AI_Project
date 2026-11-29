import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
from pathlib import Path
from src.extraction import extract_salary_slip
from src.verify import route
from datetime import datetime

#DIR = Path("data/salary_slips")
DIR = Path("data/Synthetic_data/salary_slips")
truth = json.loads((DIR / "truth.json").read_text(encoding="utf-8"))

# slip ke field naam -> truth.json ke key
FIELDS = {
    "employee_name": "employee_name",
    "employer_name": "employer_name",
    "gross_salary": "gross_salary",
    "total_deductions": "total_deductions",
    "net_salary": "net_salary",
}

def same(a, b):
    if isinstance(a, str) and isinstance(b, str):
        return a.strip().lower() == b.strip().lower()
    return a == b

def to_ym(period):
    if not period:
        return None
    return datetime.strptime(period.strip().title(), "%B %Y").strftime("%Y-%m")

correct = total = manual = 0
pt = ct = 0

for rec in truth["records"]:
    text = (DIR / rec["file"]).read_text(encoding="utf-8")
    r = extract_salary_slip(text)
    pt += r["prompt_tokens"]; ct += r["completion_tokens"]
    print(f"\n== {rec['file']} ({rec['type']})")
    if r["status"] != "ok":
        print("  status:", r["status"], r.get("reason"))
        manual += 1
        total += len(FIELDS) + 1
        continue
    slip = r["data"]
    rt = route(slip, text)
    if rt["route"] == "manual_review":
        manual += 1
    print("  route:", rt["route"], rt["reasons"])

    for f, key in FIELDS.items():
        got = getattr(slip, f).value
        exp = rec[key]
        ok = same(got, exp)
        correct += ok
        total += 1
        print(f"  {f}: expected={exp} | got={got} | {'match' if ok else 'MISMATCH'}")

    got_m = slip.pay_month.value
    exp_m = to_ym(rec.get("pay_period"))
    ok_m = (got_m == exp_m)
    correct += ok_m
    total += 1
    print(f"  pay_month: expected={exp_m} | got={got_m} | {'match' if ok_m else 'MISMATCH'}")
    

print(f"\nField accuracy: {correct}/{total}")
print(f"Routed to manual_review: {manual}/{len(truth['records'])}")
print(f"Tokens: prompt={pt} completion={ct}")