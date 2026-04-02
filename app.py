# -----------------------------
# Imports
# -----------------------------
import streamlit as st
import chromadb
from sentence_transformers import SentenceTransformer
import requests

import fitz  # PyMuPDF
from PIL import Image
import io


# -----------------------------
# Streamlit Page Config
# -----------------------------
st.set_page_config(page_title="Handbook AI Assistant")

st.title("📚 Handbook AI Assistant")
st.write("Chat with your student handbook.")


# -----------------------------
# Utility: Show PDF Page
# -----------------------------
def show_pdf_page(page_number):

    pdf_path = "data/raw/handbook.pdf"

    doc = fitz.open(pdf_path)
    page = doc.load_page(page_number - 1)

    pix = page.get_pixmap()

    img_bytes = pix.tobytes("png")

    image = Image.open(io.BytesIO(img_bytes))

    st.image(image, caption=f"Page {page_number}")

    doc.close()


# -----------------------------
# Load Embedding Model
# -----------------------------
@st.cache_resource
def load_model():
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


model = load_model()


# -----------------------------
# Connect ChromaDB
# -----------------------------
@st.cache_resource
def load_collection():
    client = chromadb.PersistentClient(path="chroma_db")
    return client.get_collection(name="handbook")


collection = load_collection()


# -----------------------------
# Chat History
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -----------------------------
# User Input
# -----------------------------
question = st.chat_input("Ask a question about the handbook")


if question:

    # Store user message
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    # -----------------------------
    # Embed Query
    # -----------------------------
    query_embedding = model.encode([question]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    # -----------------------------
    # Build Context
    # -----------------------------
    seen_pages = set()
    context = ""
    sources = []

    for doc, meta in zip(documents, metadatas):
        page = meta["page"]

        if page not in seen_pages:
            seen_pages.add(page)
            sources.append(page)

            context += f"\nPage {page}: {doc}\n"

    # -----------------------------
    # Prompt for LLM
    # -----------------------------
    prompt = f"""
You are a handbook question-answering system.

STRICT RULES:
1. Use ONLY the provided context.
2. Do NOT interpret or infer information.
3. If the answer is not clearly written in the context, respond:
   "The answer is not available in the handbook."
4. Quote relevant information.
5. Always include page number citation.

Context:
{context}

Question:
{question}

Answer:
"""

    # -----------------------------
    # Call Ollama API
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

    if "response" in data:
        answer = data["response"]
    else:
        answer = "Error generating answer."

    # -----------------------------
    # Show Assistant Response
    # -----------------------------
    with st.chat_message("assistant"):

        st.markdown(answer)

        st.subheader("📄 Sources")

        for page in sources:

            with st.expander(f"Page {page}"):
                show_pdf_page(page)

    # Save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    # -----------------------------
    # Retrieval Debug Panel
    # -----------------------------
    with st.expander("🔎 Retrieval Debug"):

        for doc, meta in zip(documents, metadatas):

            st.write(f"Page {meta['page']}")
            st.write(doc[:400])
            st.write("---")