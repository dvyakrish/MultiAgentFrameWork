import { test, expect } from '@playwright/test';

test('FR-FA-03-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.fill('#username', 'tomsmith');
  await page.fill('#password', 'SuperSecretPassword!');
  await page.click('button[type="submit"]');

  // Assertions
  await expect(page.locator('.flash.error')).toBeVisible();
  await expect(page.locator('body')).toContainText('is wrong.');
  await expect(page.locator('body')).toContainText('The system shall not navigate to the secure area page.');

});

