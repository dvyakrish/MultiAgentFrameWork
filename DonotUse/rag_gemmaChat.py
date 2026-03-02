# -*- coding: utf-8 -*-

import pdfplumber
import re
import json
import os
import faiss
import torch
import numpy as np

from transformers import AutoTokenizer, AutoModel


# ============================================================
# CONFIG
# ============================================================

PDF_PATH = "requirements.pdf"
STORE_PATH = "requirements_store.json"
INDEX_PATH = "requirements.index"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

print("Loading embedding model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME).to(DEVICE)

model.eval()


# ============================================================
# EMBEDDING FUNCTION (MEAN POOLING CORRECT)
# ============================================================

def embed_text(text):

    if isinstance(text, list):
        text = " ".join(text)

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    ).to(DEVICE)

    with torch.no_grad():
        outputs = model(**inputs)

    last_hidden = outputs.last_hidden_state
    attention_mask = inputs['attention_mask']

    mask = attention_mask.unsqueeze(-1).expand(last_hidden.size()).float()

    summed = torch.sum(last_hidden * mask, dim=1)

    counts = torch.clamp(mask.sum(dim=1), min=1e-9)

    mean_pooled = summed / counts

    return mean_pooled.cpu().numpy().astype("float32")


# ============================================================
# EXTRACT TEXT FROM PDF
# ============================================================

def extract_pdf_text(pdf_path):

    print("Extracting PDF text...")

    text = ""

    with pdfplumber.open(pdf_path) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


# ============================================================
# SPLIT REQUIREMENTS USING SAFE REGEX BOUNDARY
# ============================================================

def split_requirements(text):

    pattern = r"(FR-[A-Z]+-\d+)(.*?)(?=FR-[A-Z]+-\d+|\n\d+\.\d+|\Z)"

    matches = re.findall(pattern, text, re.DOTALL)

    requirements = []

    for req_id, body in matches:

        requirements.append({

            "requirement_id": req_id.strip(),

            "raw_text": body.strip()

        })

    print(f"Total requirements found: {len(requirements)}")

    return requirements


# ============================================================
# PARSE EACH REQUIREMENT USING LABEL REGEX
# ============================================================

def extract_section(text, label):

    pattern = rf"{label}:\s*(.*?)(?=Description:|Preconditions:|User Actions:|Expected Behavior:|Expected System Behavior:|Validation|FR-[A-Z]+-\d+|\n\d+\.\d+|\Z)"

    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)

    if match:

        content = match.group(1).strip()

        parts = re.split(r"[•\n]", content)

        return [p.strip() for p in parts if p.strip()]

    return []


def parse_requirement(req):

    raw = req["raw_text"]

    parsed = {

        "requirement_id": req["requirement_id"],

        "description": "",

        "preconditions": [],

        "user_actions": [],

        "expected_behavior": [],

        "validation_error_handling": [],

        "content": ""
    }

    desc = extract_section(raw, "Description")
    pre = extract_section(raw, "Preconditions")
    actions = extract_section(raw, "User Actions")
    expected = extract_section(raw, "Expected Behavior") \
        or extract_section(raw, "Expected System Behavior")

    validation = extract_section(raw, "Validation / Error Handling") \
        or extract_section(raw, "Validation")

    parsed["description"] = " ".join(desc)
    parsed["preconditions"] = pre
    parsed["user_actions"] = actions
    parsed["expected_behavior"] = expected
    parsed["validation_error_handling"] = validation

    parsed["content"] = " ".join([

        parsed["requirement_id"],

        parsed["description"],

        " ".join(parsed["preconditions"]),

        " ".join(parsed["user_actions"]),

        " ".join(parsed["expected_behavior"])

    ])

    return parsed


# ============================================================
# BUILD FAISS INDEX
# ============================================================

def build_faiss_index(requirements):

    print("Building FAISS index...")

    embeddings = []

    for req in requirements:

        emb = embed_text(req["content"])

        embeddings.append(emb)

    embeddings = np.vstack(embeddings)

    faiss.normalize_L2(embeddings)

    dim = embeddings.shape[1]

    index = faiss.IndexFlatIP(dim)

    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)

    print("FAISS index saved.")

    return index


# ============================================================
# SAVE REQUIREMENTS STORE
# ============================================================

def save_requirements(requirements):

    output = {

        "metadata": {

            "total_requirements": len(requirements),

            "model": MODEL_NAME

        },

        "requirements": requirements
    }

    with open(STORE_PATH, "w", encoding="utf-8") as f:

        json.dump(output, f, indent=2, ensure_ascii=False)

    print("requirements_store.json saved.")


# ============================================================
# QUERY FUNCTION
# ============================================================

def query_requirements(query, requirements, index, top_k=5):

    query_emb = embed_text(query)

    faiss.normalize_L2(query_emb)

    distances, indices = index.search(query_emb, top_k)

    semantic = [requirements[i] for i in indices[0]]

    exact = [

        req for req in requirements

        if query.lower() in req["content"].lower()

    ]

    return {

        "query": query,

        "exact_matches": exact,

        "semantic_matches": semantic

    }


# ============================================================
# MAIN
# ============================================================

def main():

    text = extract_pdf_text(PDF_PATH)

    raw_reqs = split_requirements(text)

    parsed_reqs = [

        parse_requirement(r)

        for r in raw_reqs
    ]

    index = build_faiss_index(parsed_reqs)

    save_requirements(parsed_reqs)

    # test query

    result = query_requirements("login", parsed_reqs, index)

    print(json.dumps(result, indent=2))


# ============================================================

if __name__ == "__main__":

    main()