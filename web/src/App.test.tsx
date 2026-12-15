import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

// Unit tests for the auth shell (R8.S3). The streamed chat flow is locked by
// the Playwright e2e (web/e2e/chat.e2e.ts) against the real backend.

const loginOk = () =>
  new Response(
    JSON.stringify({ token: "jwt-test", expires_at: "2026-12-16T12:00:00Z" }),
    { status: 200, headers: { "Content-Type": "application/json" } },
  );

describe("App", () => {
  beforeEach(() => {
    localStorage.clear();
  });
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it("renders the login form when no token is stored", () => {
    render(<App />);
    expect(screen.getByTestId("login-form")).toBeInTheDocument();
    expect(screen.getByTestId("login-password")).toBeInTheDocument();
    expect(screen.getByTestId("login-agent-name")).toBeInTheDocument();
  });

  it("logs in and shows the chat composer", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => loginOk()));
    render(<App />);
    fireEvent.change(screen.getByTestId("login-password"), {
      target: { value: "test-password-123" },
    });
    fireEvent.change(screen.getByTestId("login-agent-name"), { target: { value: "ann" } });
    fireEvent.click(screen.getByTestId("login-submit"));
    await waitFor(() => expect(screen.getByTestId("chat-input")).toBeInTheDocument());
    expect(localStorage.getItem("taxdome_token")).toBe("jwt-test");
    expect(screen.getByTestId("new-session")).toBeInTheDocument();
  });

  it("stays on the login form with an error on 401", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({ error: "unauthorized" }), { status: 401 })),
    );
    render(<App />);
    fireEvent.change(screen.getByTestId("login-password"), { target: { value: "wrong" } });
    fireEvent.change(screen.getByTestId("login-agent-name"), { target: { value: "ann" } });
    fireEvent.click(screen.getByTestId("login-submit"));
    await waitFor(() => expect(screen.getByRole("alert")).toBeInTheDocument());
    expect(screen.getByTestId("login-form")).toBeInTheDocument();
    expect(localStorage.getItem("taxdome_token")).toBeNull();
  });
});