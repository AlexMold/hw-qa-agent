# TaxDome Help Q&A - take-home assignment

Internal Q&A service over the public docs at help.taxdome.com, built as a
graded take-home: 6-8 focused hours, then a proposal, a deployed demo, docs and
a private repo TaxDome reviewers read end to end (history included).

Preference from the brief: **Python backend, TypeScript UI, Docker**, secrets in
the environment and out of the repo, redeploy from the repo that is safe to run
twice, and the docs corpus rebuildable **from the ingestion script alone**.

Deadline: **December 16, 2026, afternoon (UTC+0)**.

## Read before you change anything

| file | what |
|---|---|
| `question-pool.md` | the 13 requirements Q1-Q13 with our defaults |
| `assumptions.md` | assumption register A-01..A-11: rationale, verification, impact |
| `docs/decision-log.md` | decisions D001..D012 |
| `docs/known-debt.md` | deferred issues and triggers to revisit |
| `docs/answers-from-taxdome.md` | what TaxDome confirmed vs left to us (2026-12-10) |
| `.context/brief/brief.md` | the assignment text (local-only) |
| `.context/research/` | dated architecture research (local-only) |

Q1-Q13 are the requirements baseline. A change that contradicts them needs a
decision-log entry.

## Hard rule: `.context/` is local-only

`.context/` holds the brief and internal research. It is git-ignored and the
repo is the submission, so **anything committed is outside**.

- Read it freely. Use it as context for requirements, design and code.
- Never copy, quote, cite or link it into a tracked file, a commit message, docs,
  code comments, the proposal, or any outbound message. Deliverables are written
  in our own words - a reader must not be able to point at a source we leaked.
- Never `git add -f` a `.context` path, never edit the `.gitignore` rule, never
  mirror the folder to another tracked location.

Check before every commit:

```bash
git status --porcelain | grep -F '.context'          # must print nothing
git log --name-only --pretty=format: | grep -F '.context'   # must print nothing
grep -rn '\.context' --exclude-dir=.git --exclude-dir=.context . | grep -v '^./.gitignore:'
```

The last grep should only show this file's own rule text.

## Working rules

- Requirements and assumptions are the graded artifact: a number needs a source,
  a measurement or a named assumption, plus how it gets verified.
- Cut scope consciously and record the cut; extras count only on a working core.
- Secrets come from the environment. No credential in the repo, in a commit, or
  in a doc - demo credentials go to the reviewers by email.
- Every NFR claim in Q1-Q13 needs code plus a runnable check; a claim without a
  check is a gap to write down, not to smooth over.
- Commit in small honest steps. The reviewer reads the history and the agent
  prompts, so keep the prompts in the repo instead of paraphrasing them.

## Status

Requirements written (Q1-Q13, A-01..A-11). Architecture researched (Python
FastAPI + TS UI + Docker + local hybrid index). Two-mode ingestion strategy
decided (D011-D012). No application code yet — `git init` starts the submission
history; the first commit must already respect `.context`.