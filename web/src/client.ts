import createClient from "openapi-fetch";
import type { paths } from "./api/generated/schema";

// Same-origin /api client (R8.S1): generated types make tsc fail on contract drift.
// Late-binding fetch wrapper so tests can stub the global fetch after import.
export const client = createClient<paths>({
  baseUrl: "",
  fetch: (input: Request) => fetch(input),
});

export const authHeaders = (token: string): Record<string, string> => ({
  Authorization: `Bearer ${token}`,
});