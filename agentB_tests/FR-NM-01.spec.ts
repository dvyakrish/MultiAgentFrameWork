import { test, expect } from '@playwright/test';

test('FR-NM-01-TC001', async ({ page }) => {

  // Navigate
  await page.goto('https://the-internet.herokuapp.com/login');

  // Actions
  // TODO: Implement action: Load /notification_message_rendered.

  // Assertions
  await expect(page.locator('body')).toContainText('The page shall display heading “Notification Message”.');
  await expect(page.locator('body')).toContainText('The page shall display a notification message above the heading,');
  await expect(page).toHaveURL(/secure/);
  await expect(page).toHaveURL(/secure/);

});

