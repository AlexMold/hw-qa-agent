# Agent prompts

How AI agents were used to build this submission. The full verbatim prompts
live in `changes/build-support-qa-mvp/reviews/*-prompt.md` (committed, one file
per spawn); this document explains the workflow and quotes the core contracts.
Nothing here is paraphrased history — the prompt files are the record.

## Workflow (plan-first, locked-test TDD)

Roles, each spawned in a **fresh context** by a Coordinator (the parent
session that owns the plan, the git history and the task checkboxes):

1. **Spec critic** — adversarial review of the change proposal + delta specs
   before approval; findings are BLOCK/DEGRADE, fixed in revisions, rechecked
   until convergence, then a human acceptance gate.
   Prompts: `spec-critic-pass1..4-prompt.md`.
2. **Test Author** — writes the behavioral suite from the approved scenarios
   BEFORE implementation; locks it (`test-lock.json`, lockCommit) and captures
   RED. Prompts: `test-author-stop-1-prompt.md`, `test-author-amend-1/2-prompt.md`,
   `test-critic-pass1-prompt.md`, `test-defect-arbiter-1-prompt.md`.
3. **Implementer** — one fresh agent per checkpoint (CP1…CP5), builds the
   tasks, runs the locked suite + gates, records red→green in a gate log,
   commits in small explicit-path steps, writes a stop report.
   Prompts: `build-cp2..5-prompt.md`, `build-stop-1..3-prompt.md`.
4. **Adversarial reviewer** — one fresh reviewer per checkpoint, review-only
   (no edits, no commits), tries to disprove the implementation against four
   rubrics; verdict PASS/DEGRADE/BLOCK by mechanical aggregation.
   Prompts: `adversarial-checkpoint-1..4-prompt.md`.

The Coordinator never implements; the Implementer never edits locked tests or
marks its own checkpoint done; the reviewer never fixes. A genuinely wrong
locked test is a STOP (TEST_DEFECT) for a human-approved amendment, not a
silent edit — see `test-amendments.md`.

## Test Author contract (verbatim, `test-author-stop-1-prompt.md`)

> **Outcome:** a locked behavioral suite in which every delta scenario has a
> test that fails for the right reason now (RED) and would pass on a correct
> implementation.
> **Constraints:** behavior through the public surface only (HTTP, rendered
> UI, CLI); each test names its scenario ID; no implementation code; the
> scenarios below are the whole contract: a behavior not in them is a
> question, not a test.
> **Success:** `trace-check.mjs` maps every scenario to a locked file; the RED
> log shows each test failing on a missing behavior, not on a boot or import
> error.
> **Stop:** all scenarios covered and RED captured, or a scenario is
> untestable (report it as a spec defect and stop).
> **Output:** test files, `test-lock.json` draft, the stop report.

## Implementer prompt shape (verbatim core, `build-cp5-prompt.md`)

The checkpoint prompt pins: the repo + approved change, the exact tasks and
their acceptance scenarios, the read-first list (proposal, specs, decision
log, locked oracle), the TDD obligation, and the hard boundaries:

> TDD (red@ BEFORE green for gate-log T8):
> 1. Before preparing, run `timeout 120 sh tests/run-locked.sh
> tests/cli/test_platform.py` on the current state → RED. Start
> reviews/gates-checkpoint-5.log with `red@<commit>: <command>` AT LINE START
> + pasted RED output + `EXIT=<non-zero>`. red@ MUST be an ancestor of your
> final gates@ commit.

> API/UI LOCK RULE: MUST NOT edit ANY lockedFiles path […] nor test-lock.json.
> lockCommit=1688376. Locked tests are the oracle. Unlocked unit tests
> allowed. Genuinely wrong locked test → STOP TEST_DEFECT.

> Commit in small honest steps with EXPLICIT paths […] — NEVER git add -A /
> git add changes/<id>/ / git commit -am, NEVER a lockedFiles path.
> `.context/` local-only: before EVERY commit `git status --porcelain |
> grep -F '.context'` must print nothing; never quote/copy .context into
> tracked files.

CP5 specifically is two-phase (user decision): the Implementer prepares all
deploy artifacts + docs + local checks with a Workers-AI-only token; the user
deploys manually; the Coordinator gathers the CF-observed evidence afterwards.
The prompt forbids fabricating deploy evidence:

> Do NOT attempt a remote deploy; do NOT fabricate CF-observed evidence.
> Prepare everything so the user's manual deploy + the Coordinator's evidence
> gathering succeed.

## Adversarial reviewer contract (verbatim core, `adversarial-checkpoint-4-prompt.md`)

> Review only — do not edit files, do not commit, do not run the
> implementation. Do not spawn reviewers or subagents of your own.

> You are the adversarial reviewer (1 fresh context). Run EVERY check in all
> four rubrics below. Bias: disprove. Start from what the task claims and try
> to break it; approval is what survives, not the goal.

> EXACT AGGREGATION (apply mechanically after writing rows): (1) ANY required
> check […] with Result `fail` OR State `notRun` → BLOCK. (2) else ANY
> optional check […] with Result `fail` → DEGRADE (PASS NOT allowed when any
> optional finding exists). (3) else → PASS. Your `verdict:` line MUST equal
> this formula over your own rows.

Findings are written in ASD-STE100 Simplified Technical English; every check
row carries a mandatory state (evaluated/notRun/notApplicable); the C15
encoding rule prevents marking a required check `fail` while claiming a
DEGRADE-level finding. Rubrics: code review (C1–C13), security/secret scan
(S1–S6), TDD/lock discipline (T1–T8), web/UI (W1–W6).

## Prompt index (all committed)

| Phase | Files |
|-------|-------|
| Spec critique | `spec-critic-pass1..4-prompt.md` (+ verdicts `spec-critic-pass*.md`) |
| Test authoring | `test-author-stop-1/2-prompt.md`, `test-author-amend-1/2-prompt.md`, `test-critic-pass1-prompt.md`, `test-defect-arbiter-1-prompt.md` |
| Implementation | `build-cp2..5-prompt.md`, `build-stop-1..3-prompt.md` |
| Adversarial review | `adversarial-checkpoint-1..4-prompt.md` (+ verdicts) |
| Gate evidence | `gates-checkpoint-1..5.log`, `gates-tests.log` |

All paths are relative to `changes/build-support-qa-mvp/reviews/`.