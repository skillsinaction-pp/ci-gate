const { defineConfig } = require('@playwright/test');
module.exports = defineConfig({
  testDir: './tests',
  reporter: [['json', { outputFile: 'test-results/results.json' }]],
  use: { baseURL: 'http://127.0.0.1:3000' },
  webServer: { command: 'python3 -m http.server 3000 --directory app',
    url: 'http://127.0.0.1:3000' },
});
