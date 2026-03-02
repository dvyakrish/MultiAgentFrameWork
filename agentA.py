# -*- coding: utf-8 -*-

import json
import sys
import numpy as np
import faiss
from pathlib import Path

# Import embedding function from rag_gemma
from rag_Gemma import embed as embed_text

INDEX_FILE = "requirements.index"
STORE_FILE = "requirement_store.json"
OUTPUT_FILE = "testable_requirements.json"

TOP_K = 20


# ========================================
# Load FAISS index
# ========================================

def load_index():

    if not Path(INDEX_FILE).exists():
        raise FileNotFoundError("requirements.index not found. Run rag_gemma.py first.")

    return faiss.read_index(INDEX_FILE)


# ========================================
# Load requirement store
# ========================================

def load_store():

    if not Path(STORE_FILE).exists():
        raise FileNotFoundError("requirement_store.json not found.")

    with open(STORE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data.get("requirements", [])


# ========================================
# Convert to testable format
# ========================================

def convert_to_testable(req):

    req_id = req["requirement_id"]

    actions = []

    assertions = []

    for action in req.get("user_actions", []):

        actions.append({
            "step": action
        })

    for expected in req.get("expected_behavior", []):

        assertions.append({
            "check": expected
        })

    if not assertions:

        assertions.append({
            "check": "Verify expected behavior"
        })

    return {

        "id": req_id,

        "requirement": [

            {
                "id": f"{req_id}-TC001",

                "actions": actions,

                "assertions": assertions
            }
        ]
    }


# ========================================
# Semantic search using FAISS
# ========================================

def semantic_search(query, index, requirements):

    query_embedding = embed_text(query)

    distances, indices = index.search(query_embedding, TOP_K)

    results = []

    for idx in indices[0]:

        if idx < len(requirements):

            req = requirements[idx]

            results.append(req)

    return results


# ========================================
# Agent A main
# ========================================

def agent_A(query):

    print(f"\nAgentA semantic search query: {query}")

    index = load_index()

    requirements = load_store()

    matched_requirements = semantic_search(query, index, requirements)

    testable = []

    for req in matched_requirements:

        converted = convert_to_testable(req)

        testable.append(converted)

    output = {

        "query": query,

        "count": len(testable),

        "requirements": testable

    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"{len(testable)} requirements written to {OUTPUT_FILE}")

    return output


# ========================================
# CLI
# ========================================

if __name__ == "__main__":

    query = "Error Handling"

    if len(sys.argv) > 1:

        query = sys.argv[1]

    agent_A(query)