import chromadb
from sentence_transformers import SentenceTransformer
import requests

# -----------------------------
# Load embedding model
# -----------------------------
print("Loading embedding model...")
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# -----------------------------
# Connect to ChromaDB
# -----------------------------
client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_collection(name="handbook")

print("✅ Connected to collection")

count = collection.count()
print("📦 Total stored chunks:", count)

# -----------------------------
# User Question
# -----------------------------
question = input("\n🔎 Enter your question: ")

# -----------------------------
# Create question embedding
# -----------------------------
query_embedding = model.encode([question]).tolist()

# -----------------------------
# Retrieve relevant chunks
# -----------------------------
results = collection.query(
    query_embeddings=query_embedding,
    n_results=5
)

documents = results["documents"][0]
metadatas = results["metadatas"][0]

print("\n📚 Retrieved Context:\n")

context = ""

for doc, meta in zip(documents, metadatas):
    page = meta["page"]
    print(f"[Page {page}]")
    print(doc[:500])
    print()
    
    context += f"\nPage {page}: {doc}\n"

# -----------------------------
# Prompt for LLM
# -----------------------------
prompt = f"""
You are a strict handbook assistant.

Rules:
1. Answer ONLY using the provided handbook context.
2. If the answer is not present, say:
   "The answer is not available in the handbook."
3. Always cite page numbers.

Handbook Context:
{context}

Question:
{question}

Answer:
"""

print("\n🤖 Generating answer using local LLM...\n")

# -----------------------------
# Call Ollama
# -----------------------------
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "mistral",
        "prompt": prompt,
        "stream": False
    }
)

data = response.json()

# -----------------------------
# Safe response handling
# -----------------------------
if "response" in data:
    answer = data["response"]
else:
    print("⚠️ Unexpected response from Ollama:")
    print(data)
    answer = "Error: could not parse model response."

print("📘 Answer:\n")
print(answer)