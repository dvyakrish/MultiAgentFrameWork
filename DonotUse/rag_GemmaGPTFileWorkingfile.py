# rag_gemma.py

import pdfplumber
import re
import json
import faiss
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModel

PDF_PATH = "requirements.pdf"
STORE_PATH = "requirements_store.json"
INDEX_PATH = "requirements.index"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME).to(DEVICE)
model.eval()

#test

def embed_text(text):

    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True).to(DEVICE)

    with torch.no_grad():
        outputs = model(**inputs)

    last_hidden = outputs.last_hidden_state
    mask = inputs['attention_mask'].unsqueeze(-1).expand(last_hidden.size()).float()

    summed = torch.sum(last_hidden * mask, dim=1)
    counts = torch.clamp(mask.sum(dim=1), min=1e-9)

    return (summed / counts).cpu().numpy().astype("float32")


def extract_pdf():

    text = ""

    with pdfplumber.open(PDF_PATH) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"

    return text


def split_requirements(text):

    pattern = re.compile(
        r'(FR-[A-Z]+-\d+)\s*:?\s*(.*?)(?=\n\s*FR-[A-Z]+-\d+\s*:|$)',
        re.DOTALL | re.MULTILINE
    )

    requirements = []

    for match in pattern.finditer(text):

        req_id = match.group(1).strip()

        req_body = match.group(2).strip()

        full_content = f"{req_id}: {req_body}"

        requirements.append({
            "requirement_id": req_id,
            "content": full_content
        })

    return requirements


def extract_section(text, label):

    pattern = rf"{label}:\s*(.*?)(?=Description:|Preconditions:|User Actions:|Expected Behavior:|Validation|FR-[A-Z]+-\d+|\Z)"

    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)

    if not match:
        return []

    content = match.group(1)

    parts = re.split(r"[•\n]", content)

    return [p.strip() for p in parts if p.strip()]


def parse_requirement(req):

    raw = req["raw"]

    parsed = {

        "requirement_id": req["requirement_id"],

        "description": " ".join(extract_section(raw, "Description")),

        "preconditions": extract_section(raw, "Preconditions"),

        "user_actions": extract_section(raw, "User Actions"),

        "expected_behavior": extract_section(raw, "Expected Behavior"),

        "validation_error_handling": extract_section(raw, "Validation"),

    }

    parsed["content"] = " ".join([
        parsed["requirement_id"],
        parsed["description"],
        " ".join(parsed["user_actions"]),
        " ".join(parsed["expected_behavior"])
    ])

    return parsed


def build_index(requirements):

    embeddings = np.vstack([embed_text(r["content"]) for r in requirements])

    faiss.normalize_L2(embeddings)

    index = faiss.IndexFlatIP(embeddings.shape[1])

    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)

    return index


def main():

    text = extract_pdf()

    raw = split_requirements(text)

    parsed = [parse_requirement(r) for r in raw]

    build_index(parsed)

    json.dump({"requirements": parsed}, open(STORE_PATH, "w"), indent=2)

    print("requirements_store.json generated")


if __name__ == "__main__":
    main()