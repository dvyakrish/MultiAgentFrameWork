import { test, expect } from '@playwright/test';

test('FR-FA-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /login.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display a heading indicating it is a “Login Page”.');
  await expect(page.locator('body')).toContainText('The page shall display an input field labeled “Username”.');
  await expect(page.locator('body')).toContainText('The page shall display an input field labeled “Password”.');
  await expect(page.locator('body')).toContainText('The page shall display a “Login” button.');

});

