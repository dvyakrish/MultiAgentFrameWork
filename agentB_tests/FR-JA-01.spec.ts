import { test, expect } from '@playwright/test';

test('FR-JA-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /javascript_alerts.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display heading “JavaScript Alerts”.');
  await expect(page.locator('body')).toContainText('The page shall display three clickable controls, labeled:');
  await expect(page.locator('body')).toContainText('“Click for JS Alert”');
  await expect(page.locator('body')).toContainText('“Click for JS Confirm”');
  await expect(page.locator('body')).toContainText('“Click for JS Prompt”');
  await expect(page.locator('body')).toContainText('The page shall display a “Result:” label where outcome text may appear.');

});

