import { test as base, expect, type Page } from "@playwright/test";

// The UI client uses same-origin /api (openapi-fetch baseUrl ""). This fixture
// forwards those requests to the REAL backend booted by tests/run-locked.sh
// (pass-through, not a mock): one app lifecycle, real HTTP behavior.
const BACKEND = "http://127.0.0.1:8000";

// Must match DEMO_PASSWORD set by tests/harness.py --serve.
export const PASSWORD = "test-password-123";

export const test = base.extend<{ forwardApi: void }>({
  forwardApi: [
    async ({ page }, use) => {
      await page.route("**/api/**", async (route) => {
        const url = new URL(route.request().url());
        const response = await route.fetch({ url: BACKEND + url.pathname + url.search });
        await route.fulfill({ response });
      });
      await use();
    },
    { auto: true },
  ],
});

export async function login(page: Page, agent = "ann"): Promise<void> {
  await page.goto("/");
  await page.getByTestId("login-form").waitFor();
  await page.getByTestId("login-password").fill(PASSWORD);
  await page.getByTestId("login-agent-name").fill(agent);
  await page.getByTestId("login-submit").click();
  await expect(page.getByTestId("chat-input")).toBeVisible();
}

export { expect };
