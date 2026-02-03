import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from pathlib import Path


def get_collection():
    persist_path = Path("index/chroma").resolve()
    print("Chroma path:", persist_path)

    client = chromadb.Client(
        Settings(
            persist_directory=str(persist_path),
            is_persistent=True,
            anonymized_telemetry=False
        )
    )
    print("CLIENT:", client)

    collection = client.get_or_create_collection(
        name="bank_knowledge",
        embedding_function=embedding_functions.DefaultEmbeddingFunction()
    )
    print("COLLECTION:", collection)

    return collection

