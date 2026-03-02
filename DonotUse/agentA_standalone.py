#should add the below script in rag_gemma py to run till Agent A.

# -------------------------------
# Example usage (standalone run)
# -------------------------------
if __name__ == "__main__":
    print("=== Agent A: PDF Requirement Query ===")

    pdf_path = "requirements.pdf"
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    print(f"Extracting text from {pdf_path}...")
    pdf_text = extract_text(pdf_path)

    print("Chunking text into segments...")
    chunks = chunk_text(pdf_text)

    print("Building or loading FAISS index...")
    index = build_or_load_index(chunks)

    query = "UI standards"
    print(f"Running query: {query}")
    results = query_document(query, chunks, index)

    print("\nRelevant Requirements (JSON):\n")
    print(json.dumps(results, indent=2))

    output_path = os.path.join(os.getcwd(), "requirements_output.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to {output_path}")
    print("=== Agent A Standalone file run complete ===")