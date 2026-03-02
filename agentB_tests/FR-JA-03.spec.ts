import { test, expect } from '@playwright/test';

test('FR-JA-03-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('Clicking “Click for JS Confirm” shall display a JavaScript confirm dialog.');
  await expect(page.locator('body')).toContainText('Clicking “Click for JS Prompt” shall display a JavaScript prompt dialog.');
  await expect(page.locator('body')).toContainText('The “Result:” area may update to reflect user actions; specific text not');
  await expect(page.locator('body')).toContainText('constrained by source.');

});

