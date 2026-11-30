def norm_name(s: str) -> str:
    return " ".join(s.split()).upper()

def cross_check(slip, card) -> dict:
    reasons = []
    a = slip.employee_name.value
    b = card.name.value
    if a is None or b is None:
        reasons.append("name: cannot compare (missing on one document)")
    elif norm_name(a) != norm_name(b):
        reasons.append("name: slip and PAN card do not match")
    return {"route": "manual_review" if reasons else "auto", "reasons": reasons}