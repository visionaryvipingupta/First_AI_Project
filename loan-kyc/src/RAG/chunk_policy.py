import re
from pathlib import Path

# Path: loan-kyc/src/RAG/chunk_policy.py -> parents[2] = loan-kyc
POLICY_PATH = (
    Path(__file__).resolve().parents[2]
    / "data" / "Synthetic_data" / "loan_policies" / "personal_loan_policy.txt"
)

# Heading: "2.", "2.1", "2.2.1" sab match karta hai
HEADING = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$")

# "Section 5.2", "Sections 8.6 and 8.7" dono pakadta hai
REF = re.compile(r"Sections?\s+(\d+(?:\.\d+)*(?:\s*(?:,|and)\s*\d+(?:\.\d+)*)*)")
NUM = re.compile(r"\d+(?:\.\d+)*")
SENT_SPLIT = re.compile(r"(?<=\.)\s+")
OVERRIDE_WORDS = ("notwithstanding", "supersedes", "overrides")


def find_refs(text, self_id):
    found = []
    for m in REF.finditer(text):
        for n in NUM.findall(m.group(1)):
            if n != self_id and n not in found:
                found.append(n)
    return found


def find_overrides(body, self_id):
    found = []
    for sent in SENT_SPLIT.split(body):
        if any(w in sent.lower() for w in OVERRIDE_WORDS):
            for n in find_refs(sent, self_id):
                if n not in found:
                    found.append(n)
    return found


def chunk_policy(path=POLICY_PATH):
    lines = Path(path).read_text(encoding="utf-8").splitlines()

    # Step 1: lines ko sections mein baanto
    sections = []
    current = None
    for line in lines:
        m = HEADING.match(line)
        if m:
            current = {"section_id": m.group(1), "title": m.group(2).strip(), "body": []}
            sections.append(current)
        elif current is not None:
            current["body"].append(line)

    # Step 2: sections ko chunks mein badlo
    chunks = []
    for s in sections:
        body = "\n".join(s["body"]).strip()
        if not body:
            continue
        sid = s["section_id"]
        parent = sid.rsplit(".", 1)[0] if "." in sid else None
        chunks.append({
            "section_id": sid,
            "title": s["title"],
            "parent": parent,
            "text": f"Section {sid} {s['title']}: {body}",
            "references": ",".join(find_refs(body, sid)),
            "overrides": ",".join(find_overrides(body, sid)),
        })
    return chunks


if __name__ == "__main__":
    chunks = chunk_policy()
    print("total chunks:", len(chunks))
    print("first:", chunks[0]["section_id"])
    print("last:", chunks[-1]["section_id"])