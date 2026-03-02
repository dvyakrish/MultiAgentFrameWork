import { test, expect } from '@playwright/test';

test('FR-EA-03-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');
  // TODO: Implement action: enable
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('After re');
  await expect(page.locator('body')).toContainText('enabling, subsequent visits to /entry_ad shall again display the ad');
  await expect(page.locator('body')).toContainText('on page load.');

});

