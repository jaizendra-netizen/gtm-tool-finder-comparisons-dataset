# gtm-tool-finder-comparisons-dataset

An open dataset of every head-to-head comparison in the [OneGTMLab GTM tool directory](https://www.onegtmlab.dev/tool-directory):
99 entries, each with its page URL and the short description of what the page compares (entry price, cost per email, rate limits, MCP,
data terms and so on). 97 are pairwise (`Apollo vs Clay`), 2 are roundups of several tools. It is exported from the free, read-only
[GTM Tool Finder API](https://gtm-tool-finder-api.jaizendra.workers.dev) (`/tools?kind=comparison`) and refreshed weekly by a GitHub Action.

| File | What it is |
|---|---|
| `comparisons.csv` / `comparisons.json` | the 99 entries, same content in both |
| `tool_comparison_counts.csv` | how many pairwise comparisons each of the 60 tools appears in |
| `comparisons.schema.json` | JSON Schema for one entry |
| `scripts/export.py` | rebuilds the files from the API (standard library only) |
| `scripts/validate.py` | checks the CSV and JSON against the schema rules and against each other |

## Columns

| Column | Meaning |
|---|---|
| `id` | stable slug, unique in the file |
| `name` | display name, for example `Apollo vs Clay` |
| `form` | `pair` or `roundup` |
| `tool_a`, `tool_b` | the two tools of a pair (split from `name` on ` vs `); empty for a roundup |
| `url` | the comparison page on onegtmlab.dev |
| `description` | short description from the directory |

## Use

```python
import csv
rows = list(csv.DictReader(open("comparisons.csv", encoding="utf-8")))
apollo = [r["name"] for r in rows if "Apollo" in (r["tool_a"], r["tool_b"])]
```

```bash
jq -r '.[] | select(.tool_a=="Clay" or .tool_b=="Clay") | .url' comparisons.json
```

## Refresh and test

```bash
python3 scripts/export.py      # pulls the live API, rewrites the files
python3 scripts/validate.py    # ok: 99 entries
python3 tests/test_dataset.py  # also checks the committed row count matches the live API
```

Built by [OneGTMLab](https://www.onegtmlab.dev), a GTM engineering agency. MIT licensed.
