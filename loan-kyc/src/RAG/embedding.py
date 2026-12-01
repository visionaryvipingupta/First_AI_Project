import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = "jina-embeddings-v5-omni-small"
BATCH = 32
_client = None


def _get_client() -> OpenAI:
    # Client pehli baar zaroorat padne par banta hai, import par nahi
    global _client
    if _client is None:
        key = os.getenv("JINA_API_KEY")
        if not key:
            raise RuntimeError("JINA_API_KEY missing in .env")
        _client = OpenAI(api_key=key, base_url="https://api.jina.ai/v1/")
    return _client


def get_embeddings(texts: list[str]) -> list[list[float]]:
    vectors = []
    for i in range(0, len(texts), BATCH):
        batch = texts[i:i + BATCH]
        resp = _get_client().embeddings.create(model=MODEL, input=batch)
        data = sorted(resp.data, key=lambda d: d.index)  # order guarantee
        vectors.extend(d.embedding for d in data)
    return vectors


def get_embedding(text: str) -> list[float]:
    return get_embeddings([text])[0]


if __name__ == "__main__":
    vecs = get_embeddings(["minimum age for salaried", "FOIR limit"])
    print("count:", len(vecs), "dims:", len(vecs[0]))