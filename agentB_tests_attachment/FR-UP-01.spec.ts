import { test, expect } from '@playwright/test';

test('FR-UP-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /upload.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display heading “File Uploader”.');
  await expect(page.locator('body')).toContainText('The page shall display a file input control allowing the user to choose a');
  await expect(page.locator('body')).toContainText('file from their system.');
  await expect(page.locator('body')).toContainText('The page shall display an “Upload” button to initiate upload.');
  await expect(page.locator('body')).toContainText('The page may present a drag');
  await expect(page.locator('body')).toContainText('and');
  await expect(page.locator('body')).toContainText('drop area for file selection per the');
  await expect(page.locator('body')).toContainText('descriptive text.');

});

