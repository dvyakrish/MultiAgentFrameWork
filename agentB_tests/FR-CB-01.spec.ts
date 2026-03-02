import { test, expect } from '@playwright/test';

test('FR-CB-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /checkboxes.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display at least two checkbox input controls, labeled');
  await expect(page.locator('body')).toContainText('“checkbox 1” and “checkbox 2” or equivalent nearby text.');

});

