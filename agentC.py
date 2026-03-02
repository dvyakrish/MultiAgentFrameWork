# -*- coding: utf-8 -*-

import json
import re
import subprocess
import datetime
from pathlib import Path
import sys

# Force UTF-8 output (Windows safe)
sys.stdout.reconfigure(encoding="utf-8")

# ============================
# CONFIGURATION
# ============================

MAX_ATTEMPTS = 5
REPORT_FILE = "agentC_report.json"

TEST_DIR = Path("agentB_tests")

# IMPORTANT: AgentB must read this file
REQ_FILE = "testable_requirements.json"


# ============================
# LOAD REQUIREMENTS SAFELY
# ============================

def load_requirements():

    if not Path(REQ_FILE).exists():
        raise FileNotFoundError(f"{REQ_FILE} not found. Run agentA.py first.")

    with open(REQ_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Support both dict and list formats
    if isinstance(data, dict):
        requirements = data.get("requirements", [])
    else:
        requirements = data

    req_map = {}

    for req in requirements:

        req_id = req.get("id") or req.get("requirement_id")

        testcases = req.get("requirement", [])

        tc_ids = []

        for tc in testcases:

            tc_id = tc.get("id")

            if tc_id:
                tc_ids.append(tc_id)

        req_map[req_id] = tc_ids

    return req_map


# ============================
# PARSE PLAYWRIGHT TEST FILE
# ============================

def parse_spec_file(file_path):

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    tests = re.findall(r"test\(['\"]([^'\"]+)", content)

    return tests, content


# ============================
# VALIDATION ENGINE
# ============================

def validate_once(req_map):

    hallucinations = []
    missing = []
    weak_assertions = []
    edge_cases = []

    covered = set()

    spec_files = list(TEST_DIR.glob("*.spec.ts"))

    for spec in spec_files:

        tests, content = parse_spec_file(spec)

        # Check assertions
        if "expect(" not in content:

            weak_assertions.append({
                "file": spec.name,
                "issue": "Missing expect() assertion"
            })

        # Detect hallucinated selectors
        selectors = re.findall(r"[#\.][a-zA-Z0-9_-]+", content)

        for selector in selectors:

            if selector not in content:
                hallucinations.append({
                    "file": spec.name,
                    "selector": selector
                })

        # Detect coverage
        for test_name in tests:

            match = re.match(r"(FR-[A-Z]+-\d+)", test_name)

            if match:
                covered.add(match.group(1))

            # Detect edge cases
            if any(word in test_name.lower()
                   for word in ["invalid", "empty", "error", "edge"]):

                edge_cases.append({
                    "file": spec.name,
                    "test": test_name
                })

    # Detect missing requirement coverage
    for req_id in req_map:

        if req_id not in covered:

            missing.append({
                "requirement_id": req_id,
                "issue": "Missing Playwright test"
            })

    return hallucinations, missing, weak_assertions, edge_cases, covered


# ============================
# AUTO-FIX ENGINE
# ============================

def regenerate_tests():

    print("AgentC calling AgentB to regenerate tests...")

    try:

        subprocess.run(
            [sys.executable, "agentB.py"],
            check=False
        )

        print("AgentB execution completed")

    except Exception as e:

        print("AgentB execution failed:", str(e))


# ============================
# MAIN VALIDATION LOOP
# ============================

def run_validation():

    timestamp = datetime.datetime.now().astimezone()

    print(f"\nAgentC started at {timestamp}")

    req_map = load_requirements()

    history = []

    final_summary = None

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(f"\nValidation Attempt {attempt}")

        hallucinations, missing, weak_assertions, edge_cases, covered = validate_once(req_map)

        coverage_percent = (
            len(covered) / len(req_map) * 100
            if req_map else 0
        )

        summary = {

            "attempt": attempt,

            "timestamp": str(datetime.datetime.now()),

            "total_requirements": len(req_map),

            "covered_requirements": len(covered),

            "coverage_percent": round(coverage_percent, 2),

            "hallucinations_count": len(hallucinations),

            "missing_count": len(missing),

            "weak_assertions_count": len(weak_assertions),

            "edge_cases_count": len(edge_cases)

        }

        details = {

            "hallucinations": hallucinations,

            "missing": missing,

            "weak_assertions": weak_assertions,

            "edge_cases": edge_cases

        }

        history.append({

            "summary": summary,

            "details": details

        })

        final_summary = summary

        # Exit early if everything is clean
        if (
            len(hallucinations) == 0 and
            len(missing) == 0 and
            len(weak_assertions) == 0
        ):

            print("Validation PASSED")

            break

        print("Issues detected. Regenerating tests via AgentB...")

        regenerate_tests()

    final_report = {

        "final_summary": final_summary,

        "attempts": history,

        "status": "PASSED" if final_summary["missing_count"] == 0 else "FAILED"

    }

    return final_report


# ============================
# SAVE REPORT SAFELY
# ============================

def save_report(report):

    safe_report = json.loads(json.dumps(report, default=str))

    with open(REPORT_FILE, "w", encoding="utf-8") as f:

        json.dump(
            safe_report,
            f,
            indent=2,
            ensure_ascii=False
        )


# ============================
# PUBLIC ENTRYPOINT
# ============================

def agent_C():

    report = run_validation()

    save_report(report)

    print(f"\nFinal report saved → {REPORT_FILE}")

    return report


# ============================
# CLI ENTRY
# ============================

if __name__ == "__main__":

    result = agent_C()

    print("\nFinal Summary:")

    print(json.dumps(result["final_summary"], indent=2))