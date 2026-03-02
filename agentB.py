# -*- coding: utf-8 -*-

"""
AgentB.py
---------
Reads testable_requirements.json from AgentA
and generates proper Playwright test scripts.

Output:
    agentB_tests/<requirement_id>.spec.ts
"""

import json
from pathlib import Path

INPUT_FILE = "testable_requirements.json"
OUTPUT_DIR = Path("agentB_tests")

OUTPUT_DIR.mkdir(exist_ok=True)


# =====================================================
# Action → Playwright mapping
# =====================================================

def map_action_to_playwright(step: str) -> str:

    step_lower = step.lower()

    # Navigation
    if "open" in step_lower or "navigate" in step_lower:
        return "await page.goto('https://the-internet.herokuapp.com/login');"

    # Username
    if "username" in step_lower:
        return "await page.fill('#username', 'tomsmith');"

    # Password
    if "password" in step_lower:
        return "await page.fill('#password', 'SuperSecretPassword!');"

    # Click login
    if "click" in step_lower and "login" in step_lower:
        return "await page.click('button[type=\"submit\"]');"

    # Generic click
    if "click" in step_lower:
        return "await page.click('button');"

    # Scroll
    if "scroll" in step_lower:
        return "await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));"

    # Enter text generic
    if "enter" in step_lower or "type" in step_lower:
        return "await page.fill('input', 'test');"

    return f"// TODO: Implement action: {step}"


# =====================================================
# Assertion → Playwright mapping
# =====================================================

def map_assertion_to_playwright(assertion: str) -> str:

    text = assertion.lower()

    if "success" in text or "logged in" in text:
        return "await expect(page).toHaveURL(/secure/);"

    if "error" in text:
        return "await expect(page.locator('.flash.error')).toBeVisible();"

    if "display" in text or "visible" in text:
        return f"await expect(page.locator('body')).toContainText('{assertion}');"

    return f"await expect(page.locator('body')).toContainText('{assertion}');"


# =====================================================
# Generate Playwright test file
# =====================================================

def generate_spec(requirement: dict):

    req_id = requirement["id"]

    file_path = OUTPUT_DIR / f"{req_id}.spec.ts"

    code = ""
    code += "import { test, expect } from '@playwright/test';\n\n"

    testcases = requirement.get("requirement", [])

    for tc in testcases:

        tc_id = tc["id"]

        code += f"test('{tc_id}', async ({{ page }}) => {{\n\n"

        code += "  // Navigate\n"
        code += "  await page.goto('https://the-internet.herokuapp.com/login');\n\n"

        # Actions
        code += "  // Actions\n"

        for action in tc.get("actions", []):

            step = action.get("step", "")

            playwright_code = map_action_to_playwright(step)

            code += f"  {playwright_code}\n"

        code += "\n"

        # Assertions
        code += "  // Assertions\n"

        for assertion in tc.get("assertions", []):

            check = assertion.get("check", "")

            playwright_code = map_assertion_to_playwright(check)

            code += f"  {playwright_code}\n"

        code += "\n});\n\n"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code)

    print(f"Generated Playwright test: {file_path}")


# =====================================================
# AgentB main
# =====================================================

def agent_B():

    print("\n=== AgentB Started ===")

    if not Path(INPUT_FILE).exists():

        raise FileNotFoundError(
            "testable_requirements.json not found. Run agentA.py first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as f:

        data = json.load(f)

    requirements = data.get("requirements", [])

    if not requirements:

        print("No requirements found.")
        return

    for requirement in requirements:

        generate_spec(requirement)

    print("\n=== AgentB Completed ===")


# =====================================================
# CLI entry
# =====================================================

if __name__ == "__main__":

    agent_B()