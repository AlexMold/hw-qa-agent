import "@testing-library/jest-dom/vitest";

// jsdom has no ResizeObserver; assistant-ui's composer/viewport use it.
class ResizeObserverStub {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}
globalThis.ResizeObserver =
  globalThis.ResizeObserver ?? (ResizeObserverStub as unknown as typeof ResizeObserver);

// jsdom provides no fetch/Request, so Node's undici globals are used - and
// undici's Request rejects relative URLs. The app uses same-origin relative
// paths (baseUrl ""), which a real browser resolves against the page origin.
// Mirror that here so unit tests exercise the same client code as the browser.
const NodeRequest = globalThis.Request;
class OriginRequest extends NodeRequest {
  constructor(input: RequestInfo | URL, init?: RequestInit) {
    if (typeof input === "string" && input.startsWith("/")) {
      input = new URL(input, window.location.origin).href;
    }
    super(input, init);
  }
}
globalThis.Request = OriginRequest as typeof Request;