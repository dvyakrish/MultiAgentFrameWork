import { test, expect } from '@playwright/test';

test('FR-JQM-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions

  // Assertions
  await expect(page.locator('body')).toContainText('Verify expected behavior');

});

