from chroma_client import get_collection


def required_authority(intent: str) -> int:
    if intent == "compliance":
        return 5
    if intent == "architecture":
        return 3
    return 2


def retrieve(query: str, intent: str):
    collection = get_collection()
    min_auth = required_authority(intent)

    results = collection.query(
        query_texts=[query],
        n_results=10
    )

    filtered = []

    # Safely get lists of documents and metadatas
    docs = results.get("documents", [])
    metas = results.get("metadatas", [])
    if not docs or not metas:
        return []

    # Iterate over returned documents and their metadata, handling missing keys safely
    for doc, meta in zip(docs[0], metas[0]):
        meta = meta or {}
        auth_raw = meta.get("authority_level", 0)
        try:
            auth = int(auth_raw)
        except Exception:
            auth = 0

        if auth >= min_auth:
            filtered.append({
                "text": doc,
                "metadata": meta
            })

    # Sort by authority level (missing or invalid values treated as 0)
    filtered.sort(
        key=lambda x: int(x["metadata"].get("authority_level", 0)) if x.get("metadata") else 0,
        reverse=True
    )

    return filtered
