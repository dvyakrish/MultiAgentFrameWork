import { test, expect } from '@playwright/test';

test('FR-NM-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('On each click, the system shall display a new notification message (text');
  await expect(page.locator('body')).toContainText('potentially different from previous message).');

});

