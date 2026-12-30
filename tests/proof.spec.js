const { test, expect } = require('@playwright/test');
test('a second failing case', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Cancel' }).click();
  await expect(page.locator('#message')).toHaveText('Booking gone');
});
