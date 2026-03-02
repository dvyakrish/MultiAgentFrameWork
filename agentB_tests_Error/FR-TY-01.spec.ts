import { test, expect } from '@playwright/test';

test('FR-TY-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /typos.
  // TODO: Implement action: Optionally refresh the page multiple times.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display descriptive text explaining that a typo may appear');
  await expect(page.locator('body')).toContainText('randomly.');
  await expect(page.locator('body')).toContainText('On some page loads, at least one word or punctuation shall be incorrect');
  await expect(page.locator('body')).toContainText('(e.g., “won,t”).');
  await expect(page.locator('body')).toContainText('On other loads, the text may render without such typo.');

});

