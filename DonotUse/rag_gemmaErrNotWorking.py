# -*- coding: utf-8 -*-
import pdfplumber
from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np
import faiss
import os
import json
import re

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
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

# -------------------------------
# Embedding with sentence-transformers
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

    if isinstance(text, dict):
        text = text.get("content", "")
    elif not isinstance(text, str):
        text = str(text)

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
            current = {"id": part.strip(), "content": ""}
        else:
            if current:
                current["content"] += part.strip() + " "
    if current:
        results.append(current)

    if not results:
        results = [{"id": "UNKNOWN", "content": requirement_text}]

    return results

# -------------------------------
# Bullet Cleaner
# -------------------------------
def clean_bullets(text):
    # Split on common bullet characters (•, -, *, etc.)
    items = re.split(r"[•\-\*]", text)
    return [i.strip() for i in items if i.strip()]

# -------------------------------
# Detailed Requirement Parser
# -------------------------------
def parse_requirement_fields(req_obj):
    """
    Parse a requirement block into structured fields.
    Splits by known labels and cleans bullet points.
    """
    text = req_obj["content"]

    fields = {
        "id": req_obj["id"],
        "description": "",
        "preconditions": "",
        "user_actions": [],
        "expected_behavior": [],
        "validation_error_handling": []
    }

    # Regex to capture each label and its content until the next label
    pattern = re.compile(
    r"Description:\s*(.*?)"
    r"(?:Preconditions:|User Actions:|Expected Behavior|Expected System Behavior|Validation|Validation / Error Handling:|$)"
    r"|Preconditions:\s*(.*?)"
    r"(?:User Actions:|Expected Behavior|Expected System Behavior|Validation|Validation / Error Handling:|$)"
    r"|User Actions:\s*(.*?)"
    r"(?:Expected Behavior|Expected System Behavior|Validation|Validation / Error Handling:|$)"
    r"|Expected (?:System )?Behavior:\s*(.*?)"
    r"(?:Validation|Validation / Error Handling:|$)"
    r"|Validation(?: / Error Handling)?:\s*(.*)",
    re.DOTALL | re.IGNORECASE
    )


    match = pattern.search(text)
    if match:
        desc, pre, actions, expected, validation = match.groups()
        if desc: fields["description"] = desc.strip()
        if pre: fields["preconditions"] = pre.strip()
        if actions: fields["user_actions"] = clean_bullets(actions)
        if expected: fields["expected_behavior"] = clean_bullets(expected)
        if validation: fields["validation_error_handling"] = clean_bullets(validation)

    return fields

# -------------------------------
# Query Document with Substring + FAISS always
# -------------------------------
def query_document(query, chunks, index, top_k=3):
    fr_blocks = []
    for chunk in chunks:
        fr_blocks.extend(split_requirements(chunk))
    parsed = [parse_requirement_fields(block) for block in fr_blocks]

    q_lower = query.lower()
    matches = []
    for req in parsed:
        blob = " ".join([
            req["description"],
            req["preconditions"],
            " ".join(req["user_actions"]),
            " ".join(req["expected_behavior"]),
            " ".join(req["validation_error_handling"])
        ]).lower()
        if q_lower in blob:
            matches.append(req)

    # Always run FAISS similarity search
    query_emb = embed_text(query).astype("float32")
    distances, indices = index.search(query_emb, top_k)
    similar = []
    for i in indices[0]:
        if i < len(parsed):
            similar.append(parsed[i])

    return {
        "status": "success" if matches else "no_match",
        "query": query,
        "results": matches,
        "similar_results": similar
    }

# -------------------------------
# Script Entry Point
# -------------------------------
if __name__ == "__main__":
    print("Starting rag_gemma pipeline...")
    if os.path.exists("requirements.pdf"):
        text = extract_text("requirements.pdf")
        chunks = chunk_text(text)
        index = build_or_load_index(chunks)

        query = "login"  # change this to any ask
        results = query_document(query, chunks, index)
        print("Query Results:", results)

        with open("requirementsExtractedOutPut.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("Results written to requirementsExtractedOutPut.json")
    else:
        print("No requirements.pdf found, skipping PDF extraction.")
