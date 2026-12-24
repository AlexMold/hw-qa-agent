#!/usr/bin/env python3
"""Monthly cost estimate at the expected volume (task 13, R10.S3, D008 cap $75).

Prints JSON {total_monthly_usd, breakdown{workers_paid, container, workers_ai, d1},
volume} and exits 0 iff the total is within the D008 cap.

Pricing sources:
- D015/D019: chat primary gemma-4-26b-a4b-it + runtime fallback glm-4.7-flash are
  free-plan models ($0 within the 300 rpm allocation); embeddings bge-m3
  $0.012/M input tokens; eval judge glm-5.3 $1.40/$4.40 per M (~$0.34/60q run);
  quality-switch gpt-oss-120b $0.35/$0.75 per M (eval-only).
- Cloudflare published rates (Workers Paid): $5/mo base; Containers included
  25 GiB-h memory + 375 vCPU-min + 200 GB-h disk, then $0.0000025/GiB-s,
  $0.000020/vCPU-s (active CPU only), $0.00000007/GB-s; D1 included 25B rows
  read + 50M rows written + 5 GB storage, then $0.001/M reads, $1.00/M writes,
  $0.75/GB-mo. Static-asset requests are free; 10M Worker requests included.

Named assumptions (verifiable against the deployed usage dashboard):
- A1: 1,000 queries/day x 30 days = 30,000 queries/mo (the requirement volume).
- A2: container awake ~300 h/mo at sustained 1,000 queries/day: busy
  business-hour traffic keeps it awake (~264 h; keep-warm crons were removed by
  D027) + off-hours on-demand traffic. standard-4 = 4 vCPU / 12 GiB / 20 GB
  (largest predefined size; standard-1/2 saturated container CPU at 20 SSE
  streams, standard-3 exposed an upstream Workers AI bottleneck, R5.S5).
- A3: ~0.5 s local CPU per query (sanitize + FTS5 + cosine + SSE); generation
  runs upstream on Workers AI, so active vCPU stays inside the included quota.
- A4: ~60 embedding tokens/query (current + previous sanitized question);
  nightly re-embed touches ~5% of the ~625k-token corpus per day (cache hits
  for unchanged chunks are free).
- A5: 4 judge eval runs + 1 quality-switch run per month (tuning cadence).
- A6: ~15 D1 rows read + ~8 rows written per query; stored state < 5 GB.
"""

from __future__ import annotations

import json
import sys

QUERIES_PER_DAY = 1000
DAYS = 30
QUERIES = QUERIES_PER_DAY * DAYS  # 30,000/mo
CAP_USD = 75.0  # D008

# --- Workers Paid base plan -------------------------------------------------
WORKERS_PAID = 5.0

# --- Container (standard-4: 4 vCPU, 12 GiB memory, 20 GB disk) --------------
AWAKE_HOURS = 300.0  # A2
MEM_GIB = 12.0
DISK_GB = 20.0
VCPU = 4.0
CPU_SECONDS_PER_QUERY = 0.5  # A3

mem_gib_hours = MEM_GIB * AWAKE_HOURS
mem_billable_s = max(0.0, mem_gib_hours - 25.0) * 3600
disk_gb_hours = DISK_GB * AWAKE_HOURS
disk_billable_s = max(0.0, disk_gb_hours - 200.0) * 3600
cpu_vcpu_s = QUERIES * CPU_SECONDS_PER_QUERY * VCPU
cpu_billable_s = max(0.0, cpu_vcpu_s - 375.0 * 60)
CONTAINER = (
    mem_billable_s * 0.0000025 + cpu_billable_s * 0.000020 + disk_billable_s * 0.00000007
)

# --- Workers AI (D015/D019) ---------------------------------------------------
CHAT_USD = 0.0  # primary + runtime fallback: free-plan models within allocation
EMBED_TOKENS_PER_QUERY = 60  # A4
CORPUS_TOKENS = 625_000
DAILY_CHANGED_FRACTION = 0.05
embed_query_tokens = QUERIES * EMBED_TOKENS_PER_QUERY
embed_nightly_tokens = CORPUS_TOKENS * DAILY_CHANGED_FRACTION * DAYS
EMBED_USD = (embed_query_tokens + embed_nightly_tokens) * 0.012 / 1_000_000
JUDGE_RUN_USD = 0.34  # D019: ~$0.34 per 60-question run (glm-5.3)
JUDGE_RUNS = 4  # A5
# one quality-switch eval run on gpt-oss-120b: 60q x (4k in, 450 out)
SWITCH_USD = 60 * (4000 * 0.35 + 450 * 0.75) / 1_000_000
WORKERS_AI = CHAT_USD + EMBED_USD + JUDGE_RUN_USD * JUDGE_RUNS + SWITCH_USD

# --- D1 -----------------------------------------------------------------------
ROWS_READ = QUERIES * 15  # A6
ROWS_WRITTEN = QUERIES * 8
STORAGE_GB = 1.0
D1 = (
    max(0.0, ROWS_READ - 25_000_000_000) * 0.001 / 1_000_000
    + max(0.0, ROWS_WRITTEN - 50_000_000) * 1.00 / 1_000_000
    + max(0.0, STORAGE_GB - 5.0) * 0.75
)


def main() -> int:
    breakdown = {
        "workers_paid": round(WORKERS_PAID, 2),
        "container": round(CONTAINER, 2),
        "workers_ai": round(WORKERS_AI, 2),
        "d1": round(D1, 2),
    }
    total = round(sum(breakdown.values()), 2)
    report = {
        "total_monthly_usd": total,
        "breakdown": breakdown,
        "volume": "1000 queries/day",
    }
    print(json.dumps(report))
    if total > CAP_USD:
        print(f"OVER the D008 cap: {total} > {CAP_USD}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())