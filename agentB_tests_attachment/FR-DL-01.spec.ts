import { test, expect } from '@playwright/test';

test('FR-DL-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /dynamic_loading.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display heading “Dynamically Loaded Page Elements”.');
  await expect(page.locator('body')).toContainText('The page shall provide two example links or sections:');
  await expect(page.locator('body')).toContainText('Example 1: Element on page that is hidden.');
  await expect(page.locator('body')).toContainText('Example 2: Element rendered after the fact.');

});

