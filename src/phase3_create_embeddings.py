import json
import chromadb
from sentence_transformers import SentenceTransformer

CHUNKS_PATH = "data/chunks.json"

print("Loading chunks...")

with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("Chunks loaded:", len(chunks))

print("Loading embedding model...")
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

print("Connecting to ChromaDB...")

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(name="handbook")

texts = [c["text"] for c in chunks]
metadatas = [{"page": c["page"]} for c in chunks]

print("Creating embeddings...")

embeddings = model.encode(texts).tolist()

ids = [str(i) for i in range(len(texts))]

collection.add(
    documents=texts,
    embeddings=embeddings,
    metadatas=metadatas,
    ids=ids
)

print("✅ Stored", len(texts), "chunks in ChromaDB")


# import chromadb
# from sentence_transformers import SentenceTransformer

# # -----------------------------
# # Paths
# # -----------------------------
# VECTOR_DB_PATH = "data/vectorstore/chroma"

# # -----------------------------
# # Load embedding model
# # -----------------------------
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # -----------------------------
# # Connect to ChromaDB
# # -----------------------------
# client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

# collection = client.get_collection("handbook_chunks")

# print("✅ Connected to collection")
# print("📦 Total stored chunks:", collection.count())


# # -----------------------------
# # Ask Question
# # -----------------------------
# query = input("\n🔎 Enter your question: ")

# # Create embedding for question
# query_embedding = model.encode([query]).tolist()

# # Search in vector DB
# results = collection.query(
#     query_embeddings=query_embedding,
#     n_results=5
# )

# # -----------------------------
# # Display Results
# # -----------------------------
# print("\n📚 Top 5 Relevant Chunks:\n")

# for i, doc in enumerate(results["documents"][0]):
#     print(f"Result {i+1}:")
#     print(doc)
#     print("-" * 80)
