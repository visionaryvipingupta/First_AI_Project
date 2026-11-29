from src.extraction import extract_salary_slip

text = open("data/salary_slips1/slip_001_clean.txt", encoding="utf-8").read()
r = extract_salary_slip(text)
print(r["status"], r["fix_attempts"], r["prompt_tokens"], r["completion_tokens"])
if r["status"] == "ok":
    print(r["data"].model_dump_json(indent=2))