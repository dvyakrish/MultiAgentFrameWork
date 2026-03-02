import { test, expect } from '@playwright/test';

test('FR-ARE-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('On each click, the system shall add a new button or UI element');
  await expect(page.locator('body')).toContainText('(commonly “Delete” in this example, although label not shown in snippet;');
  await expect(page.locator('body')).toContainText('exact label is not constrained).');

});

