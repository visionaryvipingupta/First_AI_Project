import chromadb
from src.RAG.index_policy import CHROMA_PATH, COLLECTION
from src.RAG.embedding import get_embedding

col = chromadb.PersistentClient(path=str(CHROMA_PATH)).get_collection(COLLECTION)

# 1) Count
print("count:", col.count())

# 2) Ek chunk id se nikalo (8.6 = Government/PSU exception)
r = col.get(ids=["8.6"], include=["documents", "metadatas", "embeddings"])
print("id:", r["ids"][0])
print("metadata:", r["metadatas"][0])
print("text starts:", r["documents"][0][:80])
print("vector dims:", len(r["embeddings"][0]))

# 3) Real query: kya sahi section upar aata hai?
q = "What is the minimum age for a salaried applicant?"
res = col.query(query_embeddings=[get_embedding(q)], n_results=3)
print("query:", q)
for sid, dist in zip(res["ids"][0], res["distances"][0]):
    print("  ", sid, round(dist, 3))