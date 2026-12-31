const { test, expect } = require('@playwright/test');
test('cancelling a booking shows the refund date', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Cancel' }).click();
  await expect(page.locator('#refund')).toHaveText('Refund within 3 working days');
});
