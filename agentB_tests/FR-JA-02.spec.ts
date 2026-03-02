import { test, expect } from '@playwright/test';

test('FR-JA-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('The browser shall display a JavaScript alert dialog. (Exact text in the dialog');
  await expect(page.locator('body')).toContainText('is not visible in the HTML; only that the button is intended to show an');
  await expect(page.locator('body')).toContainText('alert.)');

});

