# Fix stop report — deploy blocker 1 (task 13, CP5)

Agent: fresh Fix-Implementer (strong), agent id a1e48c9d-e1fc-4906-9f53-bed59b3bfda1.
Commit: `3ccf0c8` `fix(deploy): drop non-existent scheduler export from cloudflare:workers` — **deploy/worker.ts only** (2 lines). Not pushed (Coordinator pushes). No task checkboxes touched. No locked file touched. No remote deploy, no OAuth config read, no `wrangler whoami`.

## Root cause

`deploy/worker.ts:12` imported `scheduler` from `cloudflare:workers`. That module does not export `scheduler` — confirmed against the current module namespace (`CloudflareWorkersModule` in `@cloudflare/workers-types@5.20261208.1`, the types bundled with wrangler 4.173.1): it exports `DurableObject`, `WorkerEntrypoint`, `RpcTarget`, `RpcStub`, `env`, `waitUntil`, etc. Server-side Worker upload validation rejected the bundle: `Uncaught SyntaxError: ... does not provide an export named 'scheduler'` (code 10021). The container image build/push was unaffected.

## Exact fix (deploy/worker.ts, 2 lines)

```diff
-import { DurableObject, scheduler } from "cloudflare:workers";
+import { DurableObject } from "cloudflare:workers";
...
-      await scheduler.wait(200);
+      await new Promise((resolve) => setTimeout(resolve, 200));
```

`setTimeout` is a standard Workers runtime global; the 200 ms readiness-probe backoff is unchanged in behavior.

## API review — deploy/worker.ts + deploy/retention-cron.ts vs current API

Checked against the official DO Containers API reference (cloudflare-docs `containers/api/durable-object-container.mdx`, production branch, via context7) and workers-types 5.20261208.1. **No other misuse found.**

| # | Item | Verdict |
|---|---|---|
| 1 | `ctx.container` in constructor + `blockConcurrencyWhile(() => container.setInactivityTimeout(...))` restore when `container?.running` | Matches the official docs example verbatim |
| 2 | `container.start({ image: container.images.base, instance: "standard-1", enableInternet: true, env })` | All documented `durable_object`-policy options. `images` is `Record<string, string>`; `base` matches the named image in wrangler.jsonc. `"standard-1"` is a valid instance size. `start()` returns `void` — fire-and-forget call is correct |
| 3 | `setInactivityTimeout(10 * 60 * 1000)` | Valid: `>0` and `≤6 h` (docs); returns `Promise<void>`, awaited |
| 4 | `getTcpPort(8000).fetch(request \| url, init)` | `getTcpPort(port): Fetcher` — correct; `AbortSignal.timeout(1000)` in probe init is supported |
| 5 | `export default { fetch, scheduled } satisfies ExportedHandler<Env>` | Correct handler shape; local `ScheduledEvent {cron, scheduledTime}` is structurally compatible with `ScheduledController` (tsc confirms) |
| 6 | `env.ASSETS.fetch(request)` | Correct Static Assets Fetcher usage. `/api/*` + `/health` match no static asset, so the Worker runs (default assets-first routing); SPA fallback applies inside `ASSETS.fetch` |
| 7 | `env.QA_CONTAINER.getByName("singleton").fetch(request)` | Valid `DurableObjectNamespace` API (newer `ctx.exports` style also exists; the configured env binding is valid) |
| 8 | D1 in retention-cron: `env.DB.prepare(sql).run()` → `result.meta.changes` | Correct D1 API. SQL untouched (locked evidence `docs/evidence/retention.json`); table list is a fixed array, no injection surface |
| 9 | Cron dispatch: `RETENTION_CRON = "15 3 * * *"` vs wrangler.jsonc triggers | Exact match; other crons (pre-warm 07:55, */5 business hours, 20:00) go to keep-warm `/health` via the DO — correct |
| 10 | wrangler.jsonc containers config (`scheduling_policy: "durable_object"`, named `images.base`, `exports` sqlite DO) | Current config shape (workers-sdk `DurableObjectContainerConfig`); already proven by the Coordinator's successful image build/push. Not modified |

## GREEN evidence (local, no deploy)

**1. wrangler dry-run — EXIT=0** (wrangler 4.173.1 from npx cache, pinned to avoid network resolution; same version family as the Coordinator's deploy):

```
$ timeout 180 npx --yes wrangler@4.173.1 deploy --dry-run --outdir var/worker-dryrun --config deploy/wrangler.jsonc
 ⛅️ wrangler 4.173.1
...
✨ Read 3 files from the assets directory .../web/dist
Total Upload: 3.62 KiB / gzip: 1.52 KiB
Your Worker has access to the following bindings:
env.QA_CONTAINER (QaContainer)   Durable Object
env.DB (taxdome-help-qa)         D1 Database
env.ASSETS                       Assets
... (ENVIRONMENT, CF_ACCOUNT_ID, D1_DATABASE_ID, CHAT_MODEL, CHAT_FALLBACK_MODEL)
The following containers are available:
- QaContainer (durable_object)
--dry-run: exiting now.
EXIT=0
```

(Container image rebuilt from Docker cache during dry-run, untagged after; nothing pushed.)

**2. TypeScript strict check — EXIT=0.** No deploy tsconfig exists in the repo, so I wrote a git-ignored one (`var/tsconfig.worker.json`, `var/` is in .gitignore) targeting `deploy/worker.ts` + `deploy/retention-cron.ts` with `strict`, `moduleResolution: bundler`, and types = `@cloudflare/workers-types/experimental` 5.20261208.1 (from the wrangler 4.173.1 npx cache):

```
$ ./web/node_modules/.bin/tsc -p var/tsconfig.worker.json
TSC_EXIT=0
```

This type-checks `ctx.container`, `ContainerStartupOptions` (image/instance), `setInactivityTimeout`, `getTcpPort`, `ExportedHandler` satisfies, and the D1/ScheduledEvent shapes against the current types.

**3. Bundle import line** (wrangler 4.173.1 dry-run writes only a README to `--outdir`, so I additionally bundled the same entry with wrangler's own esbuild, `--format=esm --external:cloudflare:workers`, output `var/worker-dryrun/worker.js`):

```
2:import { DurableObject } from "cloudflare:workers";
```

Zero `scheduler` references remain in the bundle.

**4. eslint:** configured for `web/` only (flat config, base path `web/`). Running it on the deploy files reports "File ignored because outside of base path" (exit 0, 0 errors). No eslint config covers `deploy/`; I did not extend lint scope. The strict tsc check above is the substantive static check.

**Honest limitation:** `--dry-run` bundles and validates config/bindings but does not perform the server-side upload validation that produced code 10021. The fix removes the only invalid import, and the remaining import (`DurableObject`) is a confirmed export of the current module namespace — so the validation error cannot recur from this cause. Final confirmation is the Coordinator's real `wrangler deploy`.

## Files changed

- `deploy/worker.ts` — committed `3ccf0c8` (2 lines: import + delay).
- `deploy/retention-cron.ts` — reviewed, **no change needed** (not committed, nothing to commit).
- `deploy/wrangler.jsonc` — **not touched by me**. Note: it carries the Coordinator's uncommitted `database_id` fill (`REPLACE_WITH_D1_DATABASE_ID` → `bda8ea63-...` in both `d1_databases` and `vars.D1_DATABASE_ID`). Left in the working tree for the Coordinator to commit; deploys read the working tree so it is already effective.
- Git-ignored helpers only: `var/tsconfig.worker.json`, `var/worker-dryrun/`, `var/commit-msg-fix-deploy-1.txt`.

Pre-commit checks: `git status --porcelain | grep -F '.context'` → empty; `git log --name-only -1 | grep -F '.context'` → empty; commit contains exactly `deploy/worker.ts`.

## Remaining deploy risk

1. Server-side upload validation only runs on the real deploy (see limitation above) — expected to pass; no other invalid import/API found.
2. Runtime behavior (container readiness ≤60 s, SSE through the DO, keep-warm crons, retention DELETE) is unverified until deployed — covered by the Coordinator's CF-observed evidence step (deploy.json, cold-start.json, nightly-refresh.json, latency-warm.json).
3. Container start failures surface as a readiness-probe timeout (100 attempts × ≤1.2 s ≈ ≤120 s) rather than a `monitor()` rejection. This matches the docs' "confirm readiness before sending traffic" guidance and is not a validation blocker; adding `monitor()` would be an enhancement, not a fix.
4. The uncommitted wrangler.jsonc `database_id` fill must land in the Coordinator's next commit so a fresh-checkout CI deploy (deploy.yml on push) does not deploy with the placeholder.

children closed: n/a