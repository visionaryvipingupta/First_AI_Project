import sys
from src.extraction import extract_salary_slip
from src.verify import route

path = sys.argv[1]
text = open(path, encoding="utf-8").read()
print(path)
print(text)
r = extract_salary_slip(text)
print("status:", r["status"], "| fix_attempts:", r["fix_attempts"],
      "| tokens:", r["prompt_tokens"], r["completion_tokens"])

if r["status"] == "ok":
    slip = r["data"]
    for name in type(slip).model_fields:
        f = getattr(slip, name)
        print(f"  {name}: {f.value} (conf {f.confidence})")
    print(route(slip, text))
else:
    print("reason:", r.get("reason"))