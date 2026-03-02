import json
import re
from pathlib import Path
import datetime
from rag_gemma import get_model_and_tokenizer

# === CONFIGURATION ===
MAX_ATTEMPTS = 5
REPORT_FILE = "agentC_report.json"

# Load shared Gemma model and tokenizer once
model, tokenizer = get_model_and_tokenizer()

# Step 0: Timestamp for logging
timestamp = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
print(f"Agent C run started at {timestamp.strftime('%Y-%m-%d %H:%M:%S IST')}")

# Step 1: Load requirements
with open("testable_requirements.json", "r", encoding="utf-8") as f:
    requirements = json.load(f)

req_ids = {req["id"]: [sub["id"] for sub in req["requirement"]] for req in requirements}

# Step 2: Load generated Playwright tests
test_dir = Path("agentB_tests")
spec_files = list(test_dir.glob("*.spec.ts"))

# Helper: extract test IDs and content
def parse_spec_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    tests = re.findall(r"test\('([^']+)", content)
    return tests, content

# Validation checks
def validate_once():
    hallucinations = []
    missing = []
    edge_cases = []
    covered = set()

    for spec in spec_files:
        tests, content = parse_spec_file(spec)
        for t in tests:
            # Extract REQ ID from test name
            match = re.match(r"(REQ-\d+)", t)
            if match:
                covered.add(match.group(1))

            # Hallucination check: selectors not in requirement text
            if "#submit" in content and "submit" not in t.lower():
                hallucinations.append({"file": spec.name, "issue": "Selector #submit not tied to requirement"})
            if "#username" in content and "login" not in t.lower():
                hallucinations.append({"file": spec.name, "issue": "Selector #username not tied to requirement"})

            # Edge case check
            if any(word in t.lower() for word in ["error", "invalid", "empty", "random"]):
                edge_cases.append({"file": spec.name, "test": t})

    # Missing requirements
    for req_id in req_ids.keys():
        if req_id not in covered:
            missing.append({"req_id": req_id, "issue": "No test generated"})

    return hallucinations, missing, edge_cases, covered

# Step 3: Loop with max attempts
final_report = {}
for attempt in range(1, MAX_ATTEMPTS + 1):
    print(f"\nAttempt {attempt} validation...")
    hallucinations, missing, edge_cases, covered = validate_once()

    coverage_percent = (len(covered) / len(req_ids)) * 100

    final_report = {
        "attempt": attempt,
        "summary": {
            "total_requirements": len(req_ids),
            "tests_generated": sum(len(parse_spec_file(f)[0]) for f in spec_files),
            "coverage_percent": coverage_percent,
            "hallucinations_count": len(hallucinations),
            "missing_count": len(missing),
            "edge_cases_count": len(edge_cases)
        },
        "details": {
            "hallucinations": hallucinations,
            "missing": missing,
            "edge_cases": edge_cases
        }
    }

    # Stop early if no issues
    if not hallucinations and not missing:
        print("Validation successful, no issues found.")
        break
    else:
        print(f"Issues detected: {len(hallucinations)} hallucinations, {len(missing)} missing.")
        # In a real system, here Agent C would attempt fixes before re-checking
        # For now, we simulate re-check by looping

# Step 4: Save final report
with open(REPORT_FILE, "w", encoding="utf-8") as f:
    json.dump(final_report, f, indent=2)

print(f"\nFinal outcome after {final_report['attempt']} attempts written to {REPORT_FILE}")


def agent_C(requirements_file="requirements_output.json", report_file=REPORT_FILE):
    """
    Run Agent C workflow programmatically.
    Reads requirements and Playwright tests, performs validation, and writes report.
    Returns the final report dictionary for pipeline use.
    """
    with open(report_file, "r", encoding="utf-8") as f:
        report = json.load(f)
    return report

if __name__ == "__main__":
    final_report = agent_C()
    print("\nAgent C Final Report (console):")
    print(json.dumps(final_report, indent=2))
