import { test, expect } from '@playwright/test';

test('FR-FA-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.fill('#username', 'tomsmith');
  await page.fill('#password', 'SuperSecretPassword!');
  await page.click('button[type="submit"]');

  // Assertions
  await expect(page).toHaveURL(/secure/);
  await expect(page.locator('body')).toContainText('is “tomsmith” and password is “SuperSecretPassword!”.');
  await expect(page).toHaveURL(/secure/);
  await expect(page).toHaveURL(/secure/);
  await expect(page.locator('body')).toContainText('exact text on that page is inferred only as “secure area” from the source');
  await expect(page.locator('body')).toContainText('and is not otherwise constrained.)');

});

