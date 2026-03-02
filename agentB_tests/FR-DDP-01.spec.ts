import { test, expect } from '@playwright/test';

test('FR-DDP-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /drag_and_drop.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall include a region that visually suggests drag');
  await expect(page.locator('body')).toContainText('and');
  await expect(page.locator('body')).toContainText('drop');
  await expect(page.locator('body')).toContainText('functionality.');

});

