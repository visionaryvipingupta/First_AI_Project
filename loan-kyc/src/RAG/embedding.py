import os
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()
apikey = os.getenv("JINA_API_KEY")

if not apikey:
    print("API Key not found!")
    raise SystemExit(1)

client = OpenAI(api_key=apikey,
                base_url="https://api.jina.ai/v1/"
    )

def get_embedding(text: str) -> list[float]:
    response = client.embeddings.create(
        model="jina-embeddings-v5-omni-small",
        input=text
    )
    return response.data[0].embedding

# Generate an embedding
def main():
    userinput=input("please provide your input: ")
    embedding = get_embedding(userinput)
    print(f"Dimensions: {len(embedding)}")  # 1536
    print(f"First 5 values: {embedding[:5]}")  # [0.023, -0.045, ...]

if __name__ == "__main__":
    main()