import chromadb

client = chromadb.Client()
collection = client.get_collection("bank_knowledge")

data = collection.get()

print("Total:", collection.count())
for meta in data["metadatas"]:
    print(meta)
