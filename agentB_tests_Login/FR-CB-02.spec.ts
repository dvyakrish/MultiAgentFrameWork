import { test, expect } from '@playwright/test';

test('FR-CB-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('On click, the target checkbox shall toggle its checked/unchecked state');
  await expect(page.locator('body')).toContainText('according to browser default behavior.');

});

