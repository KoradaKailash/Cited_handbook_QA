import chromadb

VECTOR_DB_PATH = "data/vectorstore/chroma"

client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

collection = client.get_collection("handbook_chunks")

print("📦 Collection count:", collection.count())
