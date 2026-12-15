# Spec critic pass 2 — scaffold-support-qa (recheck)

reviewed: proposal.md, tasks.md, specs/scaffold/spec.md | reviewedBy: spec-critic | pass: 2 | scope: recheck of pass-1 findings F1–F10 only, against revision 1 | method: read-only artifact review; no gates run; no file edited but this report

Settled pass-1 checks A2 and A6 carry no finding; this recheck does not re-run them. No new requirements-class finding is raised. Each F row gives the resolved state and the artifact lines that carry the fix.

## Checks (A1-A8)

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | R1-R4 | evaluated | PASS — F5 resolved |
| A2 | dependency order | tasks 1-3 | notRun | settled PASS in pass 1; not re-run |
| A3 | Testing Strategy gap | R2.S2, R3.S2, R4.S2 | evaluated | PASS — F1 resolved |
| A4 | vague acceptance | R1.S1, R2.S1 | evaluated | PASS — F6, F8 resolved |
| A5 | decision conflict | D003 | evaluated | PASS — F7 resolved |
| A6 | scope leak | tasks 1-3 | notRun | settled PASS in pass 1; not re-run |
| A7 | refusal space | - | notApplicable | - |
| A8 | invariant gap | - | notApplicable | - |

## Findings resolution (F1–F10)

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| F1 | negative gate smokes | A3 | evaluated | resolved — gates.sh runs one negative smoke per gate (inject, assert exit 1, revert); ci.yml runs gates.sh, so a mis-wired gate fails CI. tasks.md:16, tasks.md:17, tasks.md:23; spec.md:23 |
| F2 | enumerated stub routes | spec-hole | evaluated | resolved — R1.S2 lists four routes and asserts the snapshot declares them with models; task 1 creates them; checkpoint checks four 501 routes. spec.md:11-12; tasks.md:8, tasks.md:20 |
| F3 | real layer modules | spec-hole | evaluated | resolved — task 1 Files lists all five layer modules; R4.S1 contract names only those real stubs; Approach defers ingest/eval to MVP. tasks.md:9; spec.md:41; proposal.md:28 |
| F4 | D1 Data design | spec-hole | evaluated | resolved — Data design defines six tables with columns, PK, FK and indexes; data row defers index-artifact layout to MVP; migration follows the design. proposal.md:31-32, proposal.md:17; tasks.md:16 |
| F5 | install/readiness Verify | A1 | evaluated | resolved — Verify installs deps (uv sync or pip install -e .[dev]), polls readiness 30x1 s, removes the container before and after. tasks.md:9 |
| F6 | boot-not-build 60 s | A4 | evaluated | resolved — R1.S1 times 60 s from boot and excludes image build; WHEN starts at container run; Verify polls readiness. spec.md:7-8; tasks.md:9 |
| F7 | gate-suite timing check | A5 (D003) | evaluated | resolved — R2 carries the 60 s SHALL; R2.S1 is timed; gates.sh has a <60 s timing assertion. spec.md:15, spec.md:19; tasks.md:16 |
| F8 | eleven-gate enumeration | A4 | evaluated | resolved — R2.S1 enumerates all eleven gates; task 3 says all 11 gates; Approach lists the same eleven. spec.md:19; tasks.md:16; proposal.md:28 |
| F9 | Dockerfile path | spec-hole | evaluated | resolved — Approach places backend/Dockerfile; task 1 Files and task 3 hadolint use the same path. proposal.md:28; tasks.md:9, tasks.md:17 |
| F10 | schema.ts drift | spec-hole | evaluated | resolved — task 2 Files includes generated/schema.ts; R3.S2 and the drift script compare snapshot and codegen output. tasks.md:13; spec.md:33-34; tasks.md:16 |

## Regression check

The fixes introduce no regression. The Data design adds spans as a child of traces; D013 names five durable tables and does not forbid a sixth, and the pass-1 fix sanctioned six tables with a design. R4.S1 no longer names ingest, so the import-linter contract judges only modules that task 1 creates. The 60 s gate budget now has a timing assertion that fails if the suite overruns; the per-gate smokes and the budget are both checked by the same script CI runs.

## Verdict

PASS — F1–F10 resolved; no regression. The change is ready for the checkpoint adversarial reviewer.

## Stop

Recheck complete. Only the failing IDs F1–F10 were examined.