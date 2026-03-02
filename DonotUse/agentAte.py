import json
import os
from rag_gemma import (
    get_model_and_tokenizer,
    build_or_load_index,
    query_document
)

# Global static base URL (configure once)
BASE_URL = "https://the-internet.herokuapp.com/"

# Load Gemma only once globally
print("Loading Gemma model...")
model, tokenizer = get_model_and_tokenizer()
print("Gemma loaded successfully.")


def requirement_to_schema(req):
    """
    Transform a raw requirement dict into schema format:
    {
      id, text, url, steps: { actions: [...], assertions: [...] }
    }
    """
    text = req.get("text", "").lower()
    schema = {
        "id": req.get("id", "UNKNOWN"),
        "text": req.get("text", ""),
        "url": BASE_URL,
        "steps": {
            "actions": [],
            "assertions": []
        }
    }

    if "login" in text:
        schema["url"] = f"{BASE_URL}/login"
        schema["steps"]["actions"] = [
            {"selector": "#username", "action": "fill", "value": "testuser"},
            {"selector": "#password", "action": "fill", "value": "password123"},
            {"selector": "#login-button", "action": "click"}
        ]
        schema["steps"]["assertions"] = [
            {"selector": "body", "assertion": f"url={BASE_URL}/dashboard"}
        ]

    elif "pdf export" in text or "export" in text:
        schema["url"] = f"{BASE_URL}/report"
        schema["steps"]["actions"] = [
            {"selector": "#export-pdf", "action": "click"}
        ]
        schema["steps"]["assertions"] = [
            {"selector": "download", "assertion": "filename contains .pdf"}
        ]

    elif "search" in text:
        schema["url"] = BASE_URL
        schema["steps"]["actions"] = [
            {"selector": "#search-box", "action": "fill", "value": "Playwright"},
            {"selector": "#search-button", "action": "click"}
        ]
        schema["steps"]["assertions"] = [
            {"selector": ".result-item", "assertion": "count>0"}
        ]

    elif "logout" in text:
        schema["url"] = f"{BASE_URL}/dashboard"
        schema["steps"]["actions"] = [
            {"selector": "#logout-button", "action": "click"}
        ]
        schema["steps"]["assertions"] = [
            {"selector": "body", "assertion": f"url={BASE_URL}/login"}
        ]

    else:
        # Fallback skeleton for unknown requirements
        schema["steps"]["actions"] = [{"selector": "body", "action": "noop"}]
        schema["steps"]["assertions"] = [{"selector": "body", "assertion": "exists"}]

    return schema


def agent_A(query="login"):
    print("=== Agent A run started ===")

    base_dir = os.getcwd()
    req_path = os.path.join(base_dir, "requirements_store.json")

    if not os.path.exists(req_path):
        return {
            "status": "error",
            "message": "requirements_store.json not found",
            "query": query,
            "results": []
        }

    with open(req_path, "r", encoding="utf-8") as f:
        requirements = json.load(f)

    print(f"Loaded {len(requirements)} requirements.")

    # Step 2: Build or load FAISS index
    index = build_or_load_index(requirements)

    # Step 3: Query FAISS
    results = query_document(query, requirements, index)

    # Step 4: Convert results into schema
    schema_results = [requirement_to_schema(r) for r in results]

    output = {
        "status": "success",
        "query": query,
        "total_matches": len(schema_results),
        "results": schema_results
    }

    # Step 5: Save schema output
    output_path = os.path.join(base_dir, "agentA_output.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4, ensure_ascii=False)

    print(f"Agent A schema output saved to {output_path}")
    print("=== Agent A run completed ===")

    return output


# Allow query from terminal
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        query = "Error Handling"

    result = agent_A(query)
    print(json.dumps(result, indent=2, ensure_ascii=False))
