# rag_gemma.py
# Production script: Extract ALL requirements correctly into structured JSON

import pdfplumber
import re
import json
import os
import faiss
import numpy as np
import torch

from transformers import AutoTokenizer, AutoModel


# ============================================================
# PATH CONFIG
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PDF_FILE = os.path.join(BASE_DIR, "requirements.pdf")

OUTPUT_JSON = os.path.join(BASE_DIR, "requirement_store.json")

INDEX_FILE = os.path.join(BASE_DIR, "requirements.index")


# ============================================================
# LOAD EMBEDDING MODEL
# ============================================================

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("Loading embedding model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME).to(DEVICE)
model.eval()


# ============================================================
# PDF TEXT EXTRACTION
# ============================================================

def extract_pdf_text(path):

    print(f"Reading PDF: {path}")

    text = ""

    with pdfplumber.open(path) as pdf:

        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    print(f"Extracted characters: {len(text)}")

    return text


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(text):

    text = re.sub(r'\r', '\n', text)
    text = re.sub(r'\n+', '\n', text)

    return text


# ============================================================
# EXTRACT SECTION BLOCK
# ============================================================

def extract_block(label, block):

    pattern = re.compile(
        rf'{label}\s*:?\s*(.*?)(?='
        r'Feature Name:|Description:|Preconditions:|User Actions:|'
        r'Expected System Behavior:|Expected Behavior:|'
        r'Validation / Error Handling:|Validation:|Error Handling:|'
        r'[A-Z]{2,}(?:-[A-Z0-9]+)*-\d+|$)',
        re.IGNORECASE | re.DOTALL
    )

    match = pattern.search(block)

    if not match:
        return []

    content = match.group(1)

    parts = re.split(r'[•\-\n]', content)

    return [p.strip() for p in parts if p.strip()]


# ============================================================
# CORE REQUIREMENT PARSER (FIXED)
# ============================================================

def parse_requirements(text):

    text = clean_text(text)

    # Match ANY requirement ID globally
    id_pattern = r'[A-Z]{2,}(?:-[A-Z0-9]+)*-\d+'

    # Find all positions of requirement IDs
    matches = list(re.finditer(id_pattern, text))

    requirements = []

    for i in range(len(matches)):

        req_id = matches[i].group()

        start = matches[i].start()

        # End at next requirement ID or end of text
        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        body = text[start + len(req_id):end].strip()

        if len(body) < 5:
            continue

        requirements.append(
            build_requirement(req_id, body)
        )

    print(f"Total requirements extracted: {len(requirements)}")

    return requirements

# ============================================================
# BUILD REQUIREMENT OBJECT
# ============================================================

def build_requirement(req_id, body):

    body_clean = re.sub(r'\s+', ' ', body).strip()

    # Structured extraction
    description_block = extract_block("Description", body)
    preconditions = extract_block("Preconditions", body)
    user_actions = extract_block("User Actions", body)

    expected_behavior = (
        extract_block("Expected System Behavior", body)
        or extract_block("Expected Behavior", body)
    )

    validation = (
        extract_block("Validation / Error Handling", body)
        or extract_block("Validation", body)
        or extract_block("Error Handling", body)
    )

    # Detect if structured labels exist
    has_labels = any([
        description_block,
        preconditions,
        user_actions,
        expected_behavior,
        validation
    ])

    # Fallback for unlabeled requirements
    if not has_labels:

        return {
            "requirement_id": req_id,
            "description": body_clean,
            "preconditions": [],
            "user_actions": [],
            "expected_behavior": [],
            "validation_error_handling": [],
            "content": f"{req_id}: {body_clean}"
        }

    description = " ".join(description_block) if description_block else body_clean

    return {
        "requirement_id": req_id,
        "description": description,
        "preconditions": preconditions,
        "user_actions": user_actions,
        "expected_behavior": expected_behavior,
        "validation_error_handling": validation,
        "content": f"{req_id}: {body_clean}"
    }


# ============================================================
# SAVE JSON STORE
# ============================================================

def save_json(requirements):

    data = {
        "requirements": requirements
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"Saved: {OUTPUT_JSON}")


# ============================================================
# BUILD FAISS INDEX
# ============================================================

def embed(text):

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    ).to(DEVICE)

    with torch.no_grad():
        output = model(**inputs)

    emb = output.last_hidden_state.mean(dim=1)

    return emb.cpu().numpy().astype("float32")


def build_index(requirements):

    print("Building FAISS index...")

    embeddings = []

    for req in requirements:
        embeddings.append(embed(req["content"]))

    embeddings = np.vstack(embeddings)

    dim = embeddings.shape[1]

    index = faiss.IndexFlatL2(dim)

    index.add(embeddings)

    faiss.write_index(index, INDEX_FILE)

    print(f"Saved FAISS index: {INDEX_FILE}")


# ============================================================
# MAIN PIPELINE
# ============================================================

def run():

    if not os.path.exists(PDF_FILE):
        raise Exception("requirements.pdf not found")

    text = extract_pdf_text(PDF_FILE)

    requirements = parse_requirements(text)

    save_json(requirements)

    build_index(requirements)

    print("\nRequirement extraction completed successfully.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    run()