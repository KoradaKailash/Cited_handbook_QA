import pdfplumber
import json
import os

PDF_PATH = "data/raw/handbook.pdf"
OUTPUT_PATH = "data/extracted_pages.json"

pages = []

with pdfplumber.open(PDF_PATH) as pdf:
    for i, page in enumerate(pdf.pages):
        text = page.extract_text()

        if text:
            pages.append({
                "page": i + 1,
                "text": text
            })

print("Total pages extracted:", len(pages))

os.makedirs("data", exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(pages, f, indent=2)

print("Saved extracted pages to:", OUTPUT_PATH)


# from pypdf import PdfReader
# import re
# import json
# import tiktoken
# from pathlib import Path

# # --------------------
# # CONFIG
# # --------------------
# RAW_DIR = Path("data/raw")
# PROCESSED_DIR = Path("data/processed")
# PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# enc = tiktoken.get_encoding("cl100k_base")

# # --------------------
# # HELPERS
# # --------------------
# def clean_text(text: str) -> str:
#     # Keep line breaks
#     text = text.replace("\r", "\n")
#     text = re.sub(r"\n{2,}", "\n\n", text)  # normalize multiple newlines
#     text = re.sub(r"[ \t]+", " ", text)     # remove extra spaces but keep newlines
#     return text.strip()


# def count_tokens(text: str) -> int:
#     return len(enc.encode(text))

# # --------------------
# # PDF INGESTION
# # --------------------
# def load_pdf(pdf_path: Path):
#     reader = PdfReader(pdf_path)
#     pages = []

#     for i, page in enumerate(reader.pages):
#         raw_text = page.extract_text()
#         if not raw_text:
#             continue

#         pages.append({
#             "page": i + 1,
#             "text": clean_text(raw_text)
#         })

#     return pages

# # --------------------
# # CHUNKING
# # --------------------
# def token_chunk(text, max_tokens=400, overlap=80):
#     tokens = enc.encode(text)
#     chunks = []

#     start = 0
#     while start < len(tokens):
#         end = start + max_tokens
#         chunk_tokens = tokens[start:end]
#         chunks.append(enc.decode(chunk_tokens))
#         start += max_tokens - overlap

#     return chunks

# def structure_aware_chunk(text):
#     # Split on double newlines (paragraph-level splitting)
#     sections = text.split("\n\n")
#     sections = [s.strip() for s in sections if len(s.strip()) > 100]

#     if len(sections) < 3:
#         return None  # fallback to token chunking

#     return sections


# # --------------------
# # FINAL CHUNK BUILDER (CORE LOGIC)
# # --------------------
# def build_chunks(pages, source_name):
#     all_chunks = []

#     for page_data in pages:
#         page = page_data["page"]
#         text = page_data["text"]

#         sections = structure_aware_chunk(text)
#         if sections is None:
#             sections = token_chunk(text)

#         for idx, chunk in enumerate(sections):
#             all_chunks.append({
#             "id": f"{source_name}_p{page}_c{idx}",
#             "text": chunk,
#             "metadata": {
#                 "source": source_name,
#                 "page": page,
#                 "chunk_index": idx,
#                 "length": len(chunk)
#             }
#         })


#     return all_chunks

# # --------------------
# # SAVE OUTPUT
# # --------------------
# def save_chunks(chunks, out_path):
#     with open(out_path, "w", encoding="utf-8") as f:
#         json.dump(chunks, f, indent=2, ensure_ascii=False)

# # --------------------
# # MAIN
# # --------------------
# if __name__ == "__main__":
#     pdf_path = RAW_DIR / "handbook.pdf"
#     source_name = "handbook"

#     pages = load_pdf(pdf_path)
#     chunks = build_chunks(pages, source_name)

#     output_path = PROCESSED_DIR / "chunks.json"
#     save_chunks(chunks, output_path)

#     print(f"✅ Created {len(chunks)} chunks")
#     print(f"📄 Saved to {output_path}")
