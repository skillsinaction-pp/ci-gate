const { test, expect } = require('@playwright/test');
test('cancelling a booking removes it', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Cancel' }).click();
  await expect(page.locator('#message')).toHaveText('Booking cancelled');
});
