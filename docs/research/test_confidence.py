"""Run python docs/research/test_confidence.py from a checkout."""
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from confidence import FIELDS, RATINGS, baseline, generate


class ConfidenceTests(unittest.TestCase):
    def test_legacy_labels(self):
        self.assertEqual(baseline({}, "date"), "unknown")
        self.assertEqual(baseline({"dateConfidence": "ruling"}, "date"), "unknown")
        self.assertEqual(baseline({"locationConfidence": "inferred"}, "location"), "low")
        self.assertEqual(baseline({"dateConfidence": "high", "v2": {"dateStatus": "interpolated"}}, "date"), "low")
        self.assertEqual(baseline({"dateConfidence": "high"}, "friends"), "unknown")

    def test_coverage_and_repeatability(self):
        rows = list(generate())
        self.assertTrue(rows)
        self.assertEqual(rows, list(generate()))
        for key, story, *ratings in rows:
            self.assertEqual(len(ratings), len(FIELDS))
            self.assertTrue(set(ratings) <= RATINGS, key)
        by_id = {r[0]: r for r in rows}
        self.assertEqual(by_id["SPL-row312-20"][2], "high")
        self.assertEqual(by_id["BF-DE1-2"][2], "high")
        for row in rows:
            if row[1] == "DW-03264":
                self.assertEqual(row[2], "disputed")
        self.assertEqual(by_id["ST-BF-25-8TH"][2 + FIELDS.index("companions")], "disputed")


if __name__ == "__main__":
    unittest.main()
