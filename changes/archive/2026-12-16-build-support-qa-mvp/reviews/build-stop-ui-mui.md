# Build stop report — UI styling with Material-UI (Implementer)

Date: 2026-12-16. Task: style the unstyled login + chat UI with MUI, minimal
effort, no custom CSS, locked e2e and gates green.

## Deps added (web/package.json, installed versions)

- `@mui/material` ^9.6.0 (installed 9.6.0)
- `@mui/icons-material` ^9.6.0 (Add, ThumbDownAltOutlined)
- `@emotion/react` ^11.14.0, `@emotion/styled` ^11.14.1
- `npm install` updated `web/package-lock.json` (+63 packages). No other deps touched.

## MUI components per screen

- **App shell (App.tsx):** `ThemeProvider` + `createTheme()` (default theme,
  blue primary) + `CssBaseline`. Wrapper lives inside `App` so the vitest
  unit tests render with the same theme. Auth state logic unchanged.
- **Login (Login.tsx):** centered `Box` (grey.100 backdrop) + `Paper` card;
  `Box component="form"` keeps `data-testid="login-form"`; `Typography` h1;
  two `TextField`s (password / name, required, fullWidth); contained `Button`
  submit; `Alert severity="error"` (native `role="alert"`) for the error text.
  Form logic, error strings and busy-state unchanged.
- **Chat (Chat.tsx):** `AppBar`/`Toolbar` with `Typography` title + agent-name
  `Chip`; sidebar `Box component="aside"` with `Button` (new-session, AddIcon),
  `Divider`, `List`/`ListSubheader`/`ListItemButton`/`ListItemText` (sessions,
  selected = active); main `Box` + `Paper` message bubbles (user = primary
  bubble right-aligned, assistant = grey.100), `Typography` body with
  `whiteSpace: pre-wrap`; sources as `Chip component="a"` links; thumbs-down
  `IconButton` + icon; feedback `TextField` (multiline) + outlined `Button`;
  composer field = `Box` (border, focus-within highlight) around
  `ComposerPrimitive.Input asChild` → MUI `TextareaAutosize` and
  `ComposerPrimitive.Send asChild` → contained `Button`.
- **Runtime kept:** `useExternalStoreRuntime`, SSE contract, 401→login,
  feedback POST all unchanged. assistant-ui primitives stay bound via
  documented `asChild` slots (Radix Slot merges props/refs/handlers) — no
  runtime rewrite.

## data-testid preservation (locked contract)

All 13 contract testids kept on the elements the tests actually interact with:

- `login-password`, `login-agent-name`, `feedback-comment`: on the real
  `<input>`/`<textarea>` via `slotProps={{ htmlInput: { "data-testid": … } }}`
  (NOT the TextField root div) so Playwright `.fill()` and testing-library
  `fireEvent.change` work.
- `login-form` on the form element; `login-submit`, `chat-send`, `new-session`,
  `thumbs-down` on the button elements (MUI Button/IconButton forward the prop;
  `chat-send` via ComposerPrimitive.Send asChild slot).
- `chat-input` on the textarea (ComposerPrimitive.Input asChild →
  TextareaAutosize forwards it).
- `message-list` on the viewport Box (ThreadPrimitive.Viewport asChild);
  `message-user`/`message-assistant` on MessagePrimitive.Root as before;
  `source-link` on the Chip anchor (`href` preserved, target/rel kept).

No locked file was edited (web/e2e/*, web/playwright.config.ts, tests/*,
test-lock.json untouched).

## New behavior: session sidebar (minimal runtime extension)

`runtime.tsx` gains `sessions` (id + first-question label, appended on `done`),
exposes `sessionId`, and `selectSession(id)` which reloads a past session via
the existing typed `GET /api/sessions/{session_id}` (agent-scoped, R4.S1):
turns → user/assistant message pairs, 401 → onUnauthorized, network failure
keeps the current thread, no-op while running. `newSession` still resets the
thread; the session list persists for the page lifetime.

## Verification (real results)

- **Locked e2e:** `timeout 180 sh tests/run-locked.sh web/e2e/chat.e2e.ts`
  (the sanctioned runner: boots tests/harness.py --serve real backend + mock
  Workers AI, then `npx playwright test e2e/chat.e2e.ts --workers=1` per
  playwright.config.ts webServer). **3 passed (2.5s), EXIT=0** — R8.S1
  streamed answer + source links + thumbs-down, R8.S2 multi-turn + new-session
  reset, R8.S3 Bearer + 401→login.
- **Gates:** `timeout 180 bash scripts/gates.sh` → ruff, mypy, pytest,
  import-linter, eslint, tsc, vitest (3/3), dependency-cruiser (37 modules,
  0 violations), openapi-drift all **PASS**; **gitleaks FAILED (EXIT=1)** on a
  PRE-EXISTING finding outside this change: `generic-api-key` in the untracked
  `changes/build-support-qa-mvp/reviews/build-cp5-perf-prompt.md` (line 15,
  the deployed demo-password literal in the CP5 perf prompt, created 06:55
  before this session). Proof it is not this change: gitleaks scoped to `web/`
  (the entire edit scope incl. the new package-lock.json) → **no leaks,
  EXIT=0**. hadolint (gate 11, never reached due to the early exit) run
  separately with the gate's exact docker command → **EXIT=0**. The negative
  smokes did not run (suite aborts at gitleaks). **Coordinator action needed:
  redact the demo password from that untracked prompt file before it is ever
  committed; the full suite cannot go green while it sits in the worktree.**
  No gate config was weakened, no file outside scope was edited.
- **New sidebar logic checked** (not covered by the locked e2e): throwaway
  Playwright script `web/var/ui-mui-check.mjs` (git-ignored) against the real
  harness backend: login → SSE answer → source href → thumbs-down → comment
  field → new-session reset → second session → sidebar lists 2 sessions →
  click first → correct turn reloaded (1 user + 1 assistant) → selected item
  highlighted. **UI CHECK OK, EXIT=0.** Servers cleaned up afterwards.
- tsc/eslint/vitest also run standalone before the suite: all EXIT=0.

## Files changed (committed)

- `web/package.json`, `web/package-lock.json` (MUI deps)
- `web/src/App.tsx` (ThemeProvider + CssBaseline)
- `web/src/Login.tsx` (MUI card)
- `web/src/Chat.tsx` (MUI chrome + sidebar)
- `web/src/runtime.tsx` (sessions list + selectSession)

## Caveats

1. **Gates EXIT=1 is external** (see above) — every gate this change touches
   is green; the single gitleaks finding predates the change and lives in an
   untracked sibling prompt file. Do not commit that file unredacted.
2. Reloaded sessions show question/answer text only: the Turn schema carries
   no citations/trace_id, so source chips and thumbs-down are hidden on
   reloaded turns (fresh turns keep them). Honest limitation of the existing
   API, noted in a code comment.
3. MUI v9 `TextareaAutosize` has no `sx` prop; that one element uses an inline
   `style` prop (borderless reset inside the sx-styled field Box). No CSS
   files, no styled-components anywhere.
4. Session list is page-lifetime (not persisted across reloads); no logout
   button added (none existed; out of scope).
5. Ran `npx vite optimize` once so the new MUI deps are pre-bundled into flat
   `.vite/deps` URLs before the e2e (the locked fixture forwards `**/api/**`;
   no @mui/@emotion path contains an `api` segment, verified). vite.config.ts
   was NOT edited (outside scope); a cold cache re-optimizes automatically.
6. No remote deploy performed (Coordinator re-deploys; UI is baked into the
   container image). No task checkboxes touched. Not pushed.

children closed: n/a