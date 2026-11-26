#!/usr/bin/env python3
"""Validate comparisons.json and comparisons.csv against the schema rules (standard library only).

python3 scripts/validate.py   -> exit 0 and 'ok: N entries' when both files are consistent.
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["id", "name", "form", "tool_a", "tool_b", "url", "description"]
URL = re.compile(r"^https://www\.onegtmlab\.dev/tool-directory/compare/[a-z0-9-]+$")
ID = re.compile(r"^[a-z0-9-]+$")


def problems(rows: list) -> list:
    out, seen = [], set()
    for i, r in enumerate(rows):
        where = f"row {i} ({r.get('id', '?')})"
        if list(r.keys()) != FIELDS:
            out.append(f"{where}: fields {list(r.keys())} != {FIELDS}")
            continue
        if not ID.match(r["id"]):
            out.append(f"{where}: bad id")
        if r["id"] in seen:
            out.append(f"{where}: duplicate id")
        seen.add(r["id"])
        # The URL slug normally equals the id; the two roundup pages are the known exceptions.
        if not URL.match(r["url"]):
            out.append(f"{where}: bad url")
        if r["form"] not in ("pair", "roundup"):
            out.append(f"{where}: bad form")
        if r["form"] == "pair" and (not r["tool_a"] or not r["tool_b"] or r["name"] != f"{r['tool_a']} vs {r['tool_b']}"):
            out.append(f"{where}: pair name does not equal 'tool_a vs tool_b'")
        if r["form"] == "roundup" and (r["tool_a"] or r["tool_b"]):
            out.append(f"{where}: roundup must have empty tool_a and tool_b")
        if not r["description"].strip():
            out.append(f"{where}: empty description")
    return out


def main() -> int:
    js = json.loads((ROOT / "comparisons.json").read_text(encoding="utf-8"))
    with open(ROOT / "comparisons.csv", newline="", encoding="utf-8") as f:
        cs = list(csv.DictReader(f))
    errs = problems(js) + [f"csv: {e}" for e in problems(cs)]
    if js != cs:
        errs.append("comparisons.json and comparisons.csv differ")
    for e in errs:
        print("FAIL", e)
    if not errs:
        print(f"ok: {len(js)} entries")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
