# rag_gemma.py
import pdfplumber
from transformers import AutoTokenizer, AutoModel, AutoModelForCausalLM
import torch
import numpy as np
import faiss
import os
import json
import re

# -------------------------------
# Shared Model Loader (Gemma-2B-IT by default)
# -------------------------------
_model = None
_tokenizer = None

def get_model_and_tokenizer(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """
    Load Gemma model and tokenizer once, with sensible defaults.
    Returns (model, tokenizer).
    """
    global _model, _tokenizer
    if _model is not None and _tokenizer is not None:
        return _model, _tokenizer

    _tokenizer = AutoTokenizer.from_pretrained(model_name)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    _model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        device_map="auto" if device == "cuda" else None
    )

    return _model, _tokenizer

# -------------------------------
# PDF Extraction and Chunking
# -------------------------------
def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def chunk_text(text, chunk_size=500):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i+chunk_size])
        chunks.append(chunk)
    return chunks

# -------------------------------
# Embedding with Gemma (for FAISS)
# -------------------------------
_embed_model = None
_embed_tokenizer = None
_embed_device = "cuda" if torch.cuda.is_available() else "cpu"

def embed_text(text, model_name="sentence-transformers/all-MiniLM-L6-v2"):

    global _embed_model, _embed_tokenizer

    if _embed_model is None:

        print("Loading embedding model once...")

        _embed_tokenizer = AutoTokenizer.from_pretrained(model_name)

        _embed_model = AutoModel.from_pretrained(model_name).to(_embed_device)

        _embed_model.eval()

    inputs = _embed_tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=True
    ).to(_embed_device)

    with torch.no_grad():
        outputs = _embed_model(**inputs)

    embedding = outputs.last_hidden_state.mean(dim=1)

    return embedding.cpu().numpy().astype("float32")

# -------------------------------
# FAISS Index Build/Load
# -------------------------------
def build_or_load_index(chunks, index_path="requirements.index"):
    if os.path.exists(index_path):
        index = faiss.read_index(index_path)
        print("Loaded existing FAISS index.")

        # --- CORRECTION START ---
        # Check both dimension and number of vectors
        test_emb = embed_text("dimension check")
        if index.d != test_emb.shape[1] or index.ntotal != len(chunks):
            print("Index mismatch detected. Rebuilding...")
            os.remove(index_path)
            embeddings = [embed_text(chunk) for chunk in chunks]
            dimension = embeddings[0].shape[1]
            index = faiss.IndexFlatL2(dimension)
            index.add(np.vstack(embeddings).astype("float32"))
            faiss.write_index(index, index_path)
            print(f"Index rebuilt and saved as {index_path}")
        # --- CORRECTION END ---
    else:
        print("Building FAISS index... this may take time.")
        embeddings = [embed_text(chunk) for chunk in chunks]
        dimension = embeddings[0].shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(np.vstack(embeddings).astype("float32"))
        faiss.write_index(index, index_path)
        print(f"Index built and saved as {index_path}")
    return index

# -------------------------------
# Query Document
# -------------------------------
def query_document(query, chunks, index, top_k=3):
    query_emb = embed_text(query).astype("float32")
    print("Query embedding shape:", query_emb.shape)
    print("Index dimension:", index.d)
    distances, indices = index.search(query_emb, top_k)

    results = []
    for rank, i in enumerate(indices[0]):
        result_obj = {
            "id": f"REQ-{rank+1:03d}",
            "requirement": split_requirements(str(chunks[i])),
            "type": "functional",  # placeholder
            "testable": True
        }
        results.append(result_obj)
    return results

# -------------------------------
# Helper: Split requirement text
# -------------------------------
def split_requirements(requirement_text):
    parts = re.split(r"(FR-[A-Z]+-\d+)", requirement_text)
    results = []
    current = {}
    for part in parts:
        if re.match(r"FR-[A-Z]+-\d+", part):
            if current:
                results.append(current)
            current = {"id": part, "content": ""}
        else:
            if current:
                current["content"] += part.strip() + " "
    if current:
        results.append(current)

    if not results:
        results = [{"id": "UNKNOWN", "content": requirement_text}]

    print("=== sentence-transformers/all-MiniLM-L6-v2 model loaded successfully with extraction of pdf chunks ===")
    return results

# -------------------------------
# Script Entry Point 
# -------------------------------
if __name__ == "__main__":
    print("Starting rag_gemma pipeline...")
    if os.path.exists("requirements.pdf"):
        text = extract_text("requirements.pdf")
        chunks = chunk_text(text)
        index = build_or_load_index(chunks)
        results = query_document("Error Handling", chunks, index)
        print("Query Results:", results)

        # Save results to requirements.json
        with open("requirements.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("Results written to requirements.json")
    else:
        print("No requirements.pdf found, skipping PDF extraction.")

"""def chunk_text(text, chunk_size=500):
    # detect section headers before splitting
    current_type = "functional"
    chunks = []
    for line in text.splitlines():
        if "Non-Functional Requirements" in line:
            current_type = "non-functional"
        elif "Functional Requirements" in line:
            current_type = "functional"
        # accumulate words into chunks with type metadata

"""
"""results = []
for rank, i in enumerate(indices[0]):
    req_type = chunk_types[i]  # lookup stored type
    if req_type == "non-functional":
        results.append({...})
"""