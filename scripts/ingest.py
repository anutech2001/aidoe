# import chromadb
# from chromadb.utils import embedding_functions
# import json
# from pathlib import Path

# from models import DocumentChunk

# client = chromadb.Client()

import json
from pathlib import Path

from models import DocumentChunk
from chroma_client import get_collection

RAW_DOCS = Path("data/raw_docs")
METADATA = Path("data/metadata")

def load_documents():
    documents = []

    for meta_file in METADATA.glob("*.json"):
        meta = json.loads(meta_file.read_text())

        doc_file = RAW_DOCS / f"{meta_file.stem}.md"
        if not doc_file.exists():
            raise FileNotFoundError(f"Missing document file: {doc_file}")

        text = doc_file.read_text()

        doc = DocumentChunk(
            document_id=meta["document_id"],
            text=text,
            knowledge_class=meta["knowledge_class"],
            authority_level=meta["authority_level"],
            domain=meta.get("domain", []),
            mandatory=meta.get("mandatory", False)
        )

        documents.append(doc)

    return documents


def ingest():
    collection = get_collection()
    docs = load_documents()

    for doc in docs:
        collection.add(
            documents=[doc.text],
            metadatas=[{
                "document_id": doc.document_id,
                "knowledge_class": doc.knowledge_class,
                "authority_level": doc.authority_level,
                "mandatory": doc.mandatory,
                "domain": ",".join(doc.domain)
            }],
            ids=[doc.document_id]
        )

    print("Ingestion completed.")
    print("Total documents in collection:", collection.count())

if __name__ == "__main__":
    ingest()