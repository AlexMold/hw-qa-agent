import { defineConfig } from "@playwright/test";

// Locked-suite Playwright config (Test Author contract):
// - 5000 ms locator/expect timeout default
// - workers=1, one app lifecycle (vite dev server below; the backend + mock
//   Workers AI are booted by tests/run-locked.sh before Playwright runs)
// - UI tests are *.e2e.ts so the vitest gate does not collect them.
export default defineConfig({
  testDir: "./e2e",
  testMatch: "**/*.e2e.ts",
  outputDir: "../var/playwright-results",
  timeout: 20000,
  expect: { timeout: 5000 },
  fullyParallel: false,
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: "http://127.0.0.1:5173",
    actionTimeout: 5000,
    navigationTimeout: 5000,
    headless: true,
  },
  webServer: {
    command: "npm run dev -- --host 127.0.0.1 --port 5173 --strictPort",
    url: "http://127.0.0.1:5173",
    timeout: 30000,
    reuseExistingServer: false,
  },
});
