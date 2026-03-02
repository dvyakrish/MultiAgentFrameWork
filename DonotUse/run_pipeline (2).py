import subprocess
from agentA import agent_A
from agentB import agent_B   # wrapper function we added
from agentC import agent_C   # wrapper function we added

def main():

    print("\n>>> Running RAG Gemma") 
    subprocess.run(["python", "rag_gemma.py"], check=True)

    print("\n>>> Running Agent A")
    result_a = agent_A("Find requirements that mention confirmation messages.")
    print(result_a)

    print("\n>>> Running Agent B")
    summary_b = agent_B("requirements_output.json")
    print(summary_b)

    print("\n>>> Running Playwright Tests")
    subprocess.run(["npx", "playwright", "test", "agentB_tests/"], check=True)

    print("\n>>> Running Agent C")
    final_report = agent_C("requirements_output.json", "agentC_report.json")
    print("Agent C validation complete.")
    print(f"Hallucinations: {final_report['summary']['hallucinations_count']}, "
          f"Missing: {final_report['summary']['missing_count']}, "
          f"Edge cases: {final_report['summary']['edge_cases_count']}")

if __name__ == "__main__":
    main()
