import json

INPUT_PATH = "data/extracted_pages.json"
OUTPUT_PATH = "data/chunks.json"

CHUNK_SIZE = 120

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    pages = json.load(f)

chunks = []

for page in pages:
    text = page["text"]
    page_number = page["page"]

    words = text.split()

    for i in range(0, len(words), CHUNK_SIZE):
        chunk_words = words[i:i+CHUNK_SIZE]
        chunk_text = " ".join(chunk_words)

        chunks.append({
            "text": chunk_text,
            "page": page_number
        })

print("Total chunks created:", len(chunks))

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(chunks, f, indent=2)

print("Saved chunks to:", OUTPUT_PATH)




# import json
# import os
# from sentence_transformers import SentenceTransformer
# import chromadb
# from chromadb.config import Settings

# # -----------------------------
# # Paths
# # -----------------------------
# CHUNKS_PATH = "data/processed/chunks.json"
# VECTOR_DB_PATH = "data/vectorstore/chroma"

# # -----------------------------
# # Load chunks
# # -----------------------------
# with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
#     chunks = json.load(f)

# print(f"📄 Loaded {len(chunks)} chunks")

# # -----------------------------
# # Load embedding model
# # -----------------------------
# model = SentenceTransformer("all-MiniLM-L6-v2")

# # -----------------------------
# # Setup ChromaDB (persistent)
# # -----------------------------
# import chromadb

# VECTOR_DB_PATH = "data/vectorstore/chroma"

# chroma_client = chromadb.PersistentClient(
#     path=VECTOR_DB_PATH
# )

# collection = chroma_client.get_or_create_collection(
#     name="handbook_chunks"
# )


# # -----------------------------
# # Create embeddings & store
# # -----------------------------
# documents = [chunk["text"] for chunk in chunks]
# metadatas = [
#     {
#         "chunk_id": chunk["id"],
#         "source": chunk["metadata"]["source"],
#         "page": chunk["metadata"]["page"],
#         "chunk_index": chunk["metadata"]["chunk_index"]
#     }
#     for chunk in chunks
# ]

# ids = [str(chunk["id"]) for chunk in chunks]

# chroma_client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

# try:
#     chroma_client.delete_collection("handbook_chunks")
# except:
#     pass

# collection = chroma_client.get_or_create_collection(name="handbook_chunks")

# embeddings = model.encode(documents, show_progress_bar=True)


# collection.add(
#     documents=documents,
#     metadatas=metadatas,
#     ids=ids,
#     embeddings=embeddings.tolist()
# )

# # Persistence is automatic in newer Chroma versions
# print("✅ Embeddings created and stored in ChromaDB")
# print(f"📦 Vector DB location: {VECTOR_DB_PATH}")

