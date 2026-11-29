import os
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

apikey = os.getenv("JINA_API_KEY")
if not apikey:
    print("API key not found!!!")
    SystemExit(1)

# Initialize OpenAI
client = OpenAI(
    api_key=apikey,
    base_url="https://api.jina.ai/v1/"
)

# Initialize local ChromaDB
chroma_client = chromadb.PersistentClient(
    path="./chroma_data"
)

# Create or get collection
collection = chroma_client.get_or_create_collection(
    name="documents"
)

def response_embedding(content:str):
    response=client.embeddings.create(
            input=content,
            model="jina-embeddings-v5-omni-small",
    )
    return response.data[0].embedding

def store_document(doc_id:str, content:str):
    embedding = response_embedding(content)
    # Store in ChromaDB
    collection.upsert(
        ids=[doc_id],
        documents= [content],
        embeddings=[embedding]
    )
    print(f"Document stored: {doc_id}")
   
def search_document(query:str):
    query_embedding = response_embedding(query)

    result = collection.query(
        query_embeddings= query_embedding,
        n_results=2
    )
    for document in result["documents"][0]:
        print(document)

def main():

    # Search
    userinput=input("provide your search query: ")
    search_document(userinput)

    # Store documents
    store_document(
        "doc4",
        "How to reset your password: Go to Settings > Security > Reset Password"
    )

    store_document(
        "doc2",
        "Changing your email: Navigate to Profile > Edit > Email Address"
    )

    store_document(
        "doc3",
        "Billing FAQ: We accept Visa, Mastercard, and PayPal"
    )

if __name__=="__main__":
    main()