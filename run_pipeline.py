# -*- coding: utf-8 -*-
# run_pipeline.py
# Master pipeline runner for AgentA → AgentB → AgentC

import subprocess
import sys
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def run_script(script_name):

    script_path = os.path.join(BASE_DIR, script_name)

    print(f"\nRunning {script_name}...")

    try:

        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            cwd=BASE_DIR
        )

        print(result.stdout)

        if result.returncode != 0:

            print(f"ERROR in {script_name}")
            print(result.stderr)

            return False

        return True

    except Exception as e:

        print(f"Exception while running {script_name}: {str(e)}")

        return False


def check_required_files():

    required = [
        "requirement_store.json",
        "requirements.index"
    ]

    missing = []

    for file in required:

        path = os.path.join(BASE_DIR, file)

        if not os.path.exists(path):
            missing.append(file)

    if missing:

        print("\nMissing required files:")
        for m in missing:
            print(f" - {m}")

        print("\nRun rag_Gemma.py first.")

        return False

    return True


def main():

    print("=" * 60)
    print("AUTOMATION PIPELINE STARTED")
    print("Time:", datetime.now())
    print("=" * 60)


    # Step 0: Check required files

    if not check_required_files():
        return


    # Step 1: AgentA

    print("\nSTEP 1: AgentA — Requirement Retrieval")

    if not run_script("agentA.py"):
        print("Pipeline stopped at AgentA")
        return


    # Step 2: AgentB

    print("\nSTEP 2: AgentB — Playwright Script Generation")

    if not run_script("agentB.py"):
        print("Pipeline stopped at AgentB")
        return


    # Step 3: AgentC

    print("\nSTEP 3: AgentC — Validation & Hallucination Detection")

    if not run_script("agentCGPTFile.py"):
        print("Pipeline stopped at AgentC")
        return


    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()