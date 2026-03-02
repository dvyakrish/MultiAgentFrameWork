import json
import os

def agent_B():
    print("=== Agent B run started ===")

    # Load requirements from Agent A's output file
    with open("requirements.json", "r", encoding="utf-8") as f:
        requirements = json.load(f)

    print(f"Loaded {len(requirements)} requirements.")

    # Ensure output folder exists
    os.makedirs("agentB_test", exist_ok=True)

    outputs = []
    for req in requirements:
        req_id = req.get("id", "UNKNOWN")
        req_text = req.get("text", "")

        # Generate Playwright scripts based on requirement text
        if "Login" in req_text:
            script = f"""
import {{ test, expect }} from '@playwright/test';

test('{req_text}', async ({'{ page }'}) => {{
    await page.goto('https://example.com/login');
    await page.fill('#username', 'testuser');
    await page.fill('#password', 'password123');
    await page.click('#login-button');
    await expect(page).toHaveURL('https://example.com/dashboard');
}});
"""
        elif "PDF export" in req_text:
            script = f"""
import {{ test, expect }} from '@playwright/test';

test('{req_text}', async ({'{ page }'}) => {{
    await page.goto('https://example.com/report');
    await page.click('#export-pdf');
    const download = await page.waitForEvent('download');
    await expect(download.suggestedFilename()).toContain('.pdf');
}});
"""
        elif "Search" in req_text:
            script = f"""
import {{ test, expect }} from '@playwright/test';

test('{req_text}', async ({'{ page }'}) => {{
    await page.goto('https://example.com');
    await page.fill('#search-box', 'Playwright');
    await page.click('#search-button');
    await expect(page.locator('.result-item')).toHaveCountGreaterThan(0);
}});
"""
        elif "Logout" in req_text:
            script = f"""
import {{ test, expect }} from '@playwright/test';

test('{req_text}', async ({'{ page }'}) => {{
    await page.goto('https://example.com/dashboard');
    await page.click('#logout-button');
    await expect(page).toHaveURL('https://example.com/login');
}});
"""
        else:
            script = f"""
import {{ test }} from '@playwright/test';

// TODO: Implement Playwright test for {req_id}: {req_text}
test('{req_text}', async ({'{ page }'}) => {{
    // Steps to be implemented
}});
"""

        # Save individual TS file
        ts_filename = os.path.join("agentB_test", f"{req_id}.spec.ts")
        with open(ts_filename, "w", encoding="utf-8") as ts_file:
            ts_file.write(script.strip())

        outputs.append({
            "id": req_id,
            "requirement": req_text,
            "playwright_script": script.strip(),
            "ts_file": ts_filename
        })

    # Save Agent B output JSON
    with open("agentB_output.json", "w", encoding="utf-8") as f:
        json.dump(outputs, f, indent=4)

    print("Agent B run completed. Output written to agentB_output.json and agentB_test/*.spec.ts")

if __name__ == "__main__":
    agent_B()
