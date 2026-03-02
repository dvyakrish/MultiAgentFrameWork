import { test, expect } from '@playwright/test';

test('FR-HV-02-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Move the mouse pointer over an image.

  // Assertions
  await expect(page.locator('body')).toContainText('While hovering over an image, the corresponding user’s name and “View');
  await expect(page.locator('body')).toContainText('profile” link shall be visible.');
  await expect(page.locator('body')).toContainText('When the mouse leaves the image area, the details may be hidden again.');

});

