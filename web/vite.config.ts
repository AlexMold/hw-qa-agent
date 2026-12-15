import { defineConfig } from "vitest/config";

export default defineConfig({
  // Pre-bundle assistant-ui: its internal module paths contain /api/ segments,
  // which the locked e2e fixture forwards to the backend. Flat .vite/deps
  // bundles keep module loading out of that glob.
  optimizeDeps: {
    include: ["@assistant-ui/react", "react", "react-dom", "openapi-fetch"],
  },
  test: {
    environment: "jsdom",
    // A real origin so relative Request URLs (/api/...) construct in jsdom.
    environmentOptions: { jsdom: { url: "http://localhost/" } },
    setupFiles: ["./src/test-setup.ts"],
  },
});
