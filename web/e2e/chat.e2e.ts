import { test, expect, login } from "./fixtures";

// Coined data-testid contract (Implementers must satisfy):
// login-form, login-password, login-agent-name, login-submit,
// chat-input, chat-send, message-list, message-user, message-assistant,
// source-link, thumbs-down, feedback-comment, new-session.
// The openapi-fetch/generated-types part of [R8.S1] is enforced by the existing
// tsc --noEmit + openapi-drift gates; these tests lock the rendered behavior.

test("[R8.S1] chat flow renders streamed answer, source links, thumbs-down", async ({ page }) => {
  await login(page);
  await page.getByTestId("chat-input").fill("how do I reset a password?");
  await page.getByTestId("chat-send").click();
  const assistant = page.getByTestId("message-assistant").last();
  await expect(assistant).toBeVisible();
  await expect(assistant).toContainText("Settings");
  const link = page.getByTestId("source-link").first();
  await expect(link).toHaveAttribute("href", /help\.taxdome\.com/);
  await page.getByTestId("thumbs-down").first().click();
  await expect(page.getByTestId("feedback-comment")).toBeVisible();
});

test("[R8.S2] multi-turn thread shows prior turns; new session resets", async ({ page }) => {
  await login(page);
  await page.getByTestId("chat-input").fill("how do I reset a password?");
  await page.getByTestId("chat-send").click();
  await expect(page.getByTestId("message-assistant").first()).toBeVisible();
  await page.getByTestId("chat-input").fill("what about two-factor authentication?");
  await page.getByTestId("chat-send").click();
  await expect(page.getByTestId("message-user")).toHaveCount(2);
  await expect(page.getByTestId("message-assistant")).toHaveCount(2);
  await page.getByTestId("new-session").click();
  await expect(page.getByTestId("message-assistant")).toHaveCount(0);
  await expect(page.getByTestId("message-user")).toHaveCount(0);
});

test("[R8.S3] login sends Bearer; a 401 returns to the login form", async ({ page }) => {
  await login(page);
  await page.getByTestId("chat-input").fill("how do I reset a password?");
  await page.getByTestId("chat-send").click();
  // A successful answer proves the stored JWT was sent as Bearer.
  await expect(page.getByTestId("message-assistant").first()).toBeVisible();
  // Simulate an expired/rejected token on the next request.
  await page.route("**/api/chat", (route) =>
    route.fulfill({
      status: 401,
      contentType: "application/json",
      body: JSON.stringify({ error: "unauthorized" }),
    }),
  );
  await page.getByTestId("chat-input").fill("another question");
  await page.getByTestId("chat-send").click();
  await expect(page.getByTestId("login-form")).toBeVisible();
});
