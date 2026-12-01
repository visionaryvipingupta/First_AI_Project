from pathlib import Path
import chromadb
from src.RAG.chunk_policy import chunk_policy
from src.RAG.embedding import get_embeddings

CHROMA_PATH = Path(__file__).resolve().parents[2] / "chroma_data"
COLLECTION = "personal_loan_policy_v1"


def build_index() -> int:
    chunks = chunk_policy()
    vectors = get_embeddings([c["text"] for c in chunks])

    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    col = client.get_or_create_collection(COLLECTION)
    col.upsert(
        ids=[c["section_id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=vectors,
        metadatas=[
            {
                "section_id": c["section_id"],
                "title": c["title"],
                "parent": c["parent"] or "",   # None Chroma metadata mein safe nahi
                "references": c["references"],
                "overrides": c["overrides"],
            }
            for c in chunks
        ],
    )
    return col.count()


if __name__ == "__main__":
    print("indexed:", build_index())