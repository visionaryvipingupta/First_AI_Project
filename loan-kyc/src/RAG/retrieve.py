import chromadb
from src.RAG.index_policy import CHROMA_PATH, COLLECTION
from src.RAG.embedding import get_embedding


def _split(s):
    return [x for x in s.split(",") if x]


def retrieve(question: str, k: int = 3) -> list[dict]:
    col = chromadb.PersistentClient(path=str(CHROMA_PATH)).get_collection(COLLECTION)

    # 1) Semantic search
    res = col.query(query_embeddings=[get_embedding(question)], n_results=k)
    hits = res["ids"][0]
    dist = dict(zip(hits, res["distances"][0]))

    # 2) Saari metadata se reverse map: kaun si clause kis se override hoti hai
    allm = col.get(include=["metadatas"])
    meta = dict(zip(allm["ids"], allm["metadatas"]))
    overridden_by = {}
    for sid, m in meta.items():
        for target in _split(m["overrides"]):
            overridden_by.setdefault(target, []).append(sid)

    # 3) Expansion: dono directions
    extra = []
    for sid in hits:
        extra += _split(meta[sid]["overrides"])      # forward: yeh jise override karta hai
        extra += overridden_by.get(sid, [])          # reverse: jo isko override karta hai
    extra = [e for e in dict.fromkeys(extra) if e in meta and e not in hits]

    # 4) Text nikalo
    final_ids = list(hits) + extra
    docs = col.get(ids=final_ids, include=["documents"])
    text = dict(zip(docs["ids"], docs["documents"]))
    return [
        {
            "section_id": sid,
            "text": text[sid],
            "distance": dist.get(sid),
            "via": "search" if sid in dist else "expanded",
        }
        for sid in final_ids
    ]


if __name__ == "__main__":
    for q in [
        "A government employee with 3 months in the job earns Rs 28,000. Is employer vintage acceptable?",
        "What is the minimum current employer vintage for a salaried applicant?",
    ]:
        print("Q:", q)
        for r in retrieve(q):
            print("  ", r["section_id"], r["via"], r["distance"])