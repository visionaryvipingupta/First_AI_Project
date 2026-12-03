import json
from pathlib import Path
from src.RAG.retrieve import retrieve

QUESTIONS = Path(__file__).resolve().parent / "retrieval_questions.json"


def main(k=3):
    items = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    answerable = [i for i in items if i["expected"]]
    hit_search = hit_final = 0

    for it in answerable:
        res = retrieve(it["question"], k=k)
        search_ids = {r["section_id"] for r in res if r["via"] == "search"}
        final_ids = {r["section_id"] for r in res}
        exp = set(it["expected"])

        hit_search += exp <= search_ids   # saare expected search se mile?
        ok = exp <= final_ids             # expansion ke baad mile?
        hit_final += ok
        if not ok:
            print("MISS", it["id"], "expected", sorted(exp), "got", sorted(final_ids))

    n = len(answerable)
    print(f"answerable: {n}, unanswerable skipped: {len(items) - n}")
    print(f"hit search-only: {hit_search}/{n}")
    print(f"hit with expansion: {hit_final}/{n}")


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)