import { test, expect } from '@playwright/test';

test('FR-DD-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /dropdown.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display a descriptive heading “Dropdown List”.');
  await expect(page.locator('body')).toContainText('The page shall present a dropdown (select element) with a default prompt');
  await expect(page.locator('body')).toContainText('“Please select an option” or equivalent text.');
  await expect(page.locator('body')).toContainText('The dropdown shall include at least “Option 1” and “Option 2” as');
  await expect(page.locator('body')).toContainText('selectable options.');

});

