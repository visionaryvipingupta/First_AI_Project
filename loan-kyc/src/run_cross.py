import sys
from src.extraction import extract_salary_slip
from src.extract_pan import extract_pan
from src.cross_check import cross_check

slip_path, pan_path = sys.argv[1], sys.argv[2]
slip_r = extract_salary_slip(open(slip_path, encoding="utf-8").read())
pan_r = extract_pan(open(pan_path, encoding="utf-8").read())

if slip_r["status"] != "ok" or pan_r["status"] != "ok":
    print("extraction failed:", slip_r["status"], pan_r["status"])
else:
    print(cross_check(slip_r["data"], pan_r["data"]))