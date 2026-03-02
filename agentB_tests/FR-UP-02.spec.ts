import { test, expect } from '@playwright/test';

test('FR-UP-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  await page.click('button');

  // Assertions
  await expect(page.locator('body')).toContainText('The system shall accept the selected file and navigate to or update the');
  await expect(page.locator('body')).toContainText('page to reflect that the file has been uploaded (confirmation text behavior');
  await expect(page.locator('body')).toContainText('is inferred from typical uploader patterns but not explicitly described in');
  await expect(page.locator('body')).toContainText('the snippet; only that user is instructed to click upload).');

});

