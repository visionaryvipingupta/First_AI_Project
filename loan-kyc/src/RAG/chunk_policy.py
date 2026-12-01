import re
from pathlib import Path

# Heading pakadne ka regex: "2.", "2.1", "2.2.1" sab match karta hai
HEADING = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$")
POLICY_PATH = (
   
    Path(__file__).resolve().parent.parent.parent
    / "data" / "Synthetic_data" / "loan_policies" / "personal_loan_policy.txt"
)
# Hard-coded cross-references: kaun sa clause kis clause ko override karta hai
OVERRIDES = {
    "8.6": ["2.3", "5.2"],
    "8.7": ["7.1"],
}

def chunk_policy(path=POLICY_PATH):
    lines = Path(path).read_text(encoding="utf-8").splitlines()

    # Step 1: lines ko sections mein baanto
    sections = []
    current = None
    for line in lines:
        m = HEADING.match(line)
        if m:
            # naya heading mila -> naya section shuru
            current = {"section_id": m.group(1), "title": m.group(2).strip(), "body": []}
            sections.append(current)
        elif current is not None:
            # heading ke baad ki lines us section ki body hain
            # (current None hai to document header hai, ignore)
            current["body"].append(line)

    # Step 2: sections ko chunks mein badlo
    chunks = []
    for s in sections:
        body = "\n".join(s["body"]).strip()
        if not body:  # sirf title, body nahi -> skip
            continue
        sid = s["section_id"]
        parent = sid.rsplit(".", 1)[0] if "." in sid else None
        chunks.append({
            "section_id": sid,
            "title": s["title"],
            "parent": parent,
            "text": f"Section {sid} {s['title']}: {body}",
            "overrides": ",".join(OVERRIDES.get(sid, [])),
        })
        
    return chunks


if __name__ == "__main__":
    
    chunks = chunk_policy()
    print("total chunks:", len(chunks))
    print("first:", chunks[0]["section_id"])
    print("last:", chunks[-1]["section_id"])