"""Platform: nightly refresh, cold start, latency, deploy, cost, docs.

Scenarios: [R2.S2] [R5.S5] [R6.S2] [R10.S1] [R10.S2] [R10.S3] [R11.S1] [R11.S2] [R11.S3]

CF-observed / long-running scenarios (nightly cron, cold start, warm latency,
deploy) cannot re-run inside the 60 s suite bound; tasks.md sanctions evidence
for them ("workflow_dispatch run + the schedule grep", "CF dashboard/wrangler
tail timestamp", "k6 against the deployed warm URL"). Their locked tests assert
the committed evidence artifact (docs/evidence/*.json) plus live fast checks
(deployed /health, auth surface) and the repo config that produces the behavior.
"""

from __future__ import annotations

import json
import re
import subprocess

import httpx

from harness import EVIDENCE, REPO, VENV_PY


def _evidence(name: str) -> dict:
    path = EVIDENCE / name
    assert path.exists(), f"evidence missing: docs/evidence/{name}"
    return json.loads(path.read_text())


def test_r2_s2_nightly_ci_refresh() -> None:
    """[R2.S2] CI cron at 03:00 UTC rebuilds + redeploys within 15 min.

    Evidence contract (docs/evidence/nightly-refresh.json):
    {run_id, trigger, elapsed_minutes: <=15, exit_code: 0,
     steps: ["rebuild", "wrangler deploy"]}
    """
    nightly = REPO / ".github" / "workflows" / "nightly.yml"
    assert nightly.exists(), "nightly workflow missing"
    text = nightly.read_text()
    assert re.search(r"cron:\s*[\"']0 3 \* \* \*[\"']", text), "cron must be 0 3 * * *"
    assert "wrangler deploy" in text, "nightly job must redeploy"
    ev = _evidence("nightly-refresh.json")
    assert ev["elapsed_minutes"] <= 15, f"nightly run too slow: {ev['elapsed_minutes']} min"
    assert ev["exit_code"] == 0
    assert "rebuild" in ev["steps"] and "wrangler deploy" in ev["steps"]


def test_r5_s5_warm_latency_budget() -> None:
    """[R5.S5] warm deployed latency at expected volume: retrieval p95 <= 300 ms,
    first token <= 2 s, complete answer p95 <= 10 s (k6, scripts/load.js).

    Evidence contract (docs/evidence/latency-warm.json):
    {tool: "k6", retrieval_p95_ms: <=300, ttft_p95_ms: <=2000,
     total_p95_ms: <=10000, volume: "1000/day, bursts to 2 rps"}
    """
    assert (REPO / "scripts" / "load.js").exists(), "k6 load script missing"
    ev = _evidence("latency-warm.json")
    assert ev["tool"] == "k6"
    assert ev["retrieval_p95_ms"] <= 300
    assert ev["ttft_p95_ms"] <= 2000
    assert ev["total_p95_ms"] <= 10000


def test_r6_s2_cold_start_on_demand() -> None:
    """[R6.S2] cold start /health 200 within 60 s; the container wakes on demand.

    D027 (2026-12-24) removed the keep-warm/pre-warm crons: the container scales
    to zero after 10 min idle and the next request pays the cold start. Only the
    03:15 retention cron remains. Evidence contract (docs/evidence/cold-start.json):
    {sleep_to_ready_seconds: <=60, source: "wrangler tail"|"dashboard",
     keep_warm_cron: false, ttft_warm_seconds: <=2}
    """
    wrangler = (REPO / "deploy" / "wrangler.jsonc").read_text()
    wrangler = re.sub(r"//.*", "", wrangler)
    config = json.loads(wrangler)
    assert config.get("crons") == ["15 3 * * *"], "only the retention cron may remain (D027)"
    assert config.get("triggers", {}).get("crons") == ["15 3 * * *"], "triggers.crons mismatch"
    ev = _evidence("cold-start.json")
    assert ev["sleep_to_ready_seconds"] <= 60
    assert ev["source"] in ("wrangler tail", "dashboard")
    assert ev["keep_warm_cron"] is False
    assert ev["ttft_warm_seconds"] <= 2


def test_r10_s1_idempotent_deploy() -> None:
    """[R10.S1] wrangler deploy twice from a clean checkout, both exit 0, service
    reachable at a public URL (live /health check).

    Evidence contract (docs/evidence/deploy.json):
    {url, clean_checkout: true, deploys: [{exit_code: 0}, {exit_code: 0}],
     reviewer_access: "email", logs: "wrangler tail", tail_sample: str}
    """
    ev = _evidence("deploy.json")
    assert ev["clean_checkout"] is True
    assert len(ev["deploys"]) >= 2 and all(d["exit_code"] == 0 for d in ev["deploys"]), (
        "both deploy runs must succeed with no manual UI steps"
    )
    url = ev["url"].rstrip("/")
    assert url.startswith("https://"), "public URL expected"
    res = httpx.get(f"{url}/health", timeout=15)
    assert res.status_code == 200, f"deployed /health not reachable: {res.status_code}"


def test_r10_s2_reviewer_access_and_observability() -> None:
    """[R10.S2] reviewers log in with the emailed password; logs visible via
    wrangler tail. Live probe: the deployed auth surface answers a wrong password
    with the generic 401 (no secret needed)."""
    ev = _evidence("deploy.json")
    assert ev["reviewer_access"] == "email", "password delivered by email (D009)"
    assert ev["logs"] == "wrangler tail" and ev.get("tail_sample"), "log visibility evidence"
    url = ev["url"].rstrip("/")
    res = httpx.post(
        f"{url}/api/auth/login",
        json={"password": "definitely-wrong-probe", "agent_name": "probe"},
        timeout=15,
    )
    assert res.status_code == 401, f"deployed login surface missing: {res.status_code}"
    assert res.json() == {"error": "unauthorized"}


def test_r10_s3_cost_cap() -> None:
    """[R10.S3] monthly cost at 1,000 queries/day <= $75 (Workers Paid + container
    + Workers AI + D1). Live arithmetic check via scripts/cost_estimate.py."""
    proc = subprocess.run(
        [str(VENV_PY), "scripts/cost_estimate.py"],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert proc.returncode == 0, (
        f"cost estimate missing behavior: exit {proc.returncode}: "
        f"{(proc.stderr or proc.stdout)[-300:]}"
    )
    report = json.loads(proc.stdout)
    assert report["total_monthly_usd"] <= 75, f"over the D008 cap: {report['total_monthly_usd']}"
    for part in ("workers_paid", "container", "workers_ai", "d1"):
        assert part in report["breakdown"], f"cost breakdown missing {part}"
    assert report["volume"] == "1000 queries/day"


def test_r11_s1_proposal_sections_and_length() -> None:
    """[R11.S1] proposal.md covers audience/problem, verifiable FR+NFR, how we
    know it worked, rollout/handoff, risks/assumptions/open questions; <=1500 words."""
    path = REPO / "proposal.md"
    assert path.exists(), "proposal.md missing"
    text = path.read_text()
    assert len(text.split()) <= 1500, f"proposal too long: {len(text.split())} words"
    low = text.lower()
    for topic in ("audience", "problem", "nfr", "rollout", "handoff", "risk", "assumption", "open question"):
        assert topic in low, f"proposal missing section topic: {topic}"
    assert "fr" in low or "functional requirement" in low


def test_r11_s2_runbook_reproduces_deploy() -> None:
    """[R11.S2] docs/runbook.md rebuilds the corpus, runs the eval and redeploys
    with no manual UI steps; scripts/check-docs.sh passes."""
    proc = subprocess.run(
        ["bash", "scripts/check-docs.sh"],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert proc.returncode == 0, (
        f"docs check missing behavior: exit {proc.returncode}: "
        f"{(proc.stderr or proc.stdout)[-300:]}"
    )
    runbook = REPO / "docs" / "runbook.md"
    assert runbook.exists(), "docs/runbook.md missing"
    text = runbook.read_text()
    assert "ingest --source=snapshot" in text, "runbook must rebuild the corpus"
    assert "eval.run" in text, "runbook must run the eval"
    assert "wrangler deploy" in text, "runbook must redeploy"


def test_r11_s3_cut_matrix_and_prompts() -> None:
    """[R11.S3] docs/known-limits.md lists conscious cuts with production-gap
    notes; docs/agent-prompts.md holds the agent prompts."""
    limits = REPO / "docs" / "known-limits.md"
    prompts = REPO / "docs" / "agent-prompts.md"
    assert limits.exists() and limits.stat().st_size > 0, "docs/known-limits.md missing"
    assert prompts.exists() and prompts.stat().st_size > 0, "docs/agent-prompts.md missing"
    low = limits.read_text().lower()
    assert "production" in low, "known-limits must carry production-gap notes"
