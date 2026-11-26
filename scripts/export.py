#!/usr/bin/env python3
"""Export every comparison entry of the GTM Tool Finder API to CSV and JSON.

python3 scripts/export.py   ->  comparisons.csv, comparisons.json (same directory as this repo's root)
Standard library only. The API is free and read-only: https://gtm-tool-finder-api.jaizendra.workers.dev
"""
import csv
import json
import pathlib
import urllib.parse
import urllib.request

BASE = "https://gtm-tool-finder-api.jaizendra.workers.dev"
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["id", "name", "form", "tool_a", "tool_b", "url", "description"]


def fetch(offset: int) -> dict:
    q = urllib.parse.urlencode({"kind": "comparison", "limit": 100, "offset": offset})
    req = urllib.request.Request(f"{BASE}/tools?{q}", headers={"Accept": "application/json", "User-Agent": "gtm-tool-finder-comparisons-dataset"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def split_name(name: str):
    """'Apollo vs Clay' -> ('pair', 'Apollo', 'Clay'). Any other name (for example
    'Cold email sending tools compared', a roundup of several tools) -> ('roundup', '', '')."""
    a, sep, b = name.partition(" vs ")
    if not sep:
        return "roundup", "", ""
    return "pair", a.strip(), b.strip()


def collect() -> list:
    rows, offset = [], 0
    while True:
        page = fetch(offset)
        for e in page["data"]:
            form, a, b = split_name(e["name"])
            rows.append({"id": e["id"], "name": e["name"], "form": form, "tool_a": a, "tool_b": b, "url": e["url"], "description": e["description"]})
        offset += len(page["data"])
        if not page["data"] or offset >= page["total"]:
            return rows


def tool_counts(rows: list) -> list:
    """How many pairwise comparisons each tool appears in: [(tool, n), ...], most first."""
    counts = {}
    for r in rows:
        if r["form"] == "pair":
            for t in (r["tool_a"], r["tool_b"]):
                counts[t] = counts.get(t, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))


def main():
    rows = sorted(collect(), key=lambda r: r["id"])
    with open(ROOT / "tool_comparison_counts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tool", "pairwise_comparisons"])
        w.writerows(tool_counts(rows))
    (ROOT / "comparisons.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(ROOT / "comparisons.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} comparisons")


if __name__ == "__main__":
    main()
