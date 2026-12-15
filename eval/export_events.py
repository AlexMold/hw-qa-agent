"""Analytics export (task 11, R7.S3): `python -m eval.export_events --format jsonl|csv`.

Reads query_events from the D1 store seam (D1_LOCAL_PATH local SQLite, else the
D1 REST API via env) and prints the export to stdout. --dry-run validates the
store read and reports the row count on stderr without exporting.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from taxdome_qa.store.d1 import D1Store

COLUMNS = (
    "id",
    "question_hash",
    "topics",
    "abstained",
    "top_score",
    "cited_urls",
    "cost",
    "latency_ms",
    "created_at",
)


def fetch_events() -> list[dict[str, object]]:
    store = D1Store()
    rows = store._query("SELECT * FROM query_events ORDER BY created_at, id")
    return [{c: row.get(c) for c in COLUMNS} for row in rows]


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="eval.export_events",
        description="Export query_events analytics as JSONL or CSV to stdout (R7.S3).",
    )
    parser.add_argument("--format", choices=("jsonl", "csv"), default="jsonl")
    parser.add_argument("--dry-run", action="store_true",
                        help="validate the store read, report the row count, export nothing")
    args = parser.parse_args()
    rows = fetch_events()
    if args.dry_run:
        print(f"query_events rows: {len(rows)}", file=sys.stderr)
        return 0
    if args.format == "jsonl":
        for row in rows:
            print(json.dumps(row))
    else:
        writer = csv.writer(sys.stdout)
        writer.writerow(COLUMNS)
        for row in rows:
            writer.writerow([row[c] for c in COLUMNS])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())