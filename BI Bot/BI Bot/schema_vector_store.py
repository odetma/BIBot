import json
import math
import os

from langchain_openai import AzureOpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_API_BASE = os.getenv("AZURE_OPENAI_API_BASE")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

VECTOR_STORE_PATH = "schema_embeddings.json"


def get_azure_embedding_function():
    """Returns an Azure OpenAI embedding function."""
    return AzureOpenAIEmbeddings(
        azure_endpoint=AZURE_OPENAI_API_BASE,
        api_key=AZURE_OPENAI_API_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
        azure_deployment=AZURE_OPENAI_EMBEDDING_DEPLOYMENT
    )


def save_schema_documents(documents, store_path=VECTOR_STORE_PATH):
    """Embeds schema documents and stores them in a local JSON vector index."""
    embedding_function = get_azure_embedding_function()
    embeddings = embedding_function.embed_documents(documents)
    records = [
        {
            "document": document,
            "embedding": embedding
        }
        for document, embedding in zip(documents, embeddings)
    ]

    with open(store_path, "w", encoding="utf-8") as f:
        json.dump({"records": records}, f)

    return len(records)


def load_schema_records(store_path=VECTOR_STORE_PATH):
    if not os.path.exists(store_path):
        raise FileNotFoundError(
            f"Schema vector store not found at {store_path}. Run create_database.py first."
        )

    with open(store_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload.get("records", [])


def cosine_similarity(left, right):
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0
    return numerator / (left_norm * right_norm)


def similarity_search_with_scores(query_text, top_k=10, store_path=VECTOR_STORE_PATH):
    embedding_function = get_azure_embedding_function()
    query_embedding = embedding_function.embed_query(query_text)
    records = load_schema_records(store_path)

    scored_records = [
        {
            "document": record["document"],
            "score": cosine_similarity(query_embedding, record["embedding"])
        }
        for record in records
    ]
    return sorted(scored_records, key=lambda record: record["score"], reverse=True)[:top_k]
