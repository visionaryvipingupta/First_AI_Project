import json
from pathlib import Path
import chromadb
from src.RAG.index_policy import CHROMA_PATH, COLLECTION
from src.RAG.embedding import get_embedding

QUESTIONS = Path(__file__).resolve().parent / "retrieval_questions.json"
MISSED = ["q09", "q10", "q18", "q19"]

col = chromadb.PersistentClient(path=str(CHROMA_PATH)).get_collection(COLLECTION)
items = {i["id"]: i for i in json.loads(QUESTIONS.read_text(encoding="utf-8"))}

for qid in MISSED:
    it = items[qid]
    res = col.query(query_embeddings=[get_embedding(it["question"])],
                    n_results=col.count())   # saare 41 chunks ka rank
    ids, dists = res["ids"][0], res["distances"][0]
    print(qid, it["question"])
    for exp in it["expected"]:
        r = ids.index(exp) + 1
        print(f"  expected {exp}: rank {r}, distance {dists[r-1]:.3f}")
    print("  top3:", [(i, round(d, 3)) for i, d in zip(ids[:3], dists[:3])])

    #LLM as judge vs Rough (evaluation metrics for word by word)for testing