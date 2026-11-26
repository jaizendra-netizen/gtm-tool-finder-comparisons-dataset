"""python3 tests/test_dataset.py : checks the committed files and the live API agree."""
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Dataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.export = load("export")
        cls.validate = load("validate")
        cls.rows = json.loads((ROOT / "comparisons.json").read_text(encoding="utf-8"))

    def test_committed_files_are_valid(self):
        self.assertEqual(self.validate.problems(self.rows), [])

    def test_split_name(self):
        self.assertEqual(self.export.split_name("Apollo vs Clay"), ("pair", "Apollo", "Clay"))
        self.assertEqual(self.export.split_name("Cold email sending tools compared"), ("roundup", "", ""))

    def test_validator_catches_bad_rows(self):
        bad = [dict(self.rows[0], url="https://example.com/x"), dict(self.rows[0])]
        self.assertTrue(self.validate.problems(bad))

    def test_live_api_row_count_matches(self):
        live = self.export.collect()
        self.assertEqual(len(live), len(self.rows), "dataset is stale: run python3 scripts/export.py")

    def test_tool_counts(self):
        counts = dict(self.export.tool_counts(self.rows))
        self.assertTrue(all(n >= 1 for n in counts.values()))
        self.assertEqual(sum(counts.values()), 2 * sum(r["form"] == "pair" for r in self.rows))


if __name__ == "__main__":
    unittest.main()
