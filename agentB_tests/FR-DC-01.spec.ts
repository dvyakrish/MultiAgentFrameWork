import { test, expect } from '@playwright/test';

test('FR-DC-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /dynamic_controls.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display descriptive text explaining that elements are');
  await expect(page.locator('body')).toContainText('changed asynchronously.');
  await expect(page.locator('body')).toContainText('The page shall display at least one control (such as a checkbox or input');
  await expect(page.locator('body')).toContainText('field) that may be dynamically enabled, disabled, added, or removed after');
  await expect(page.locator('body')).toContainText('user actions.');

});

