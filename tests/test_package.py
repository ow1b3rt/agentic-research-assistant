import csv
import io
import json
from pathlib import Path
import unittest

from scripts.package_study import build_package


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.study = json.loads((EXAMPLES / "study.json").read_text(encoding="utf-8"))
        self.review = json.loads((EXAMPLES / "review.json").read_text(encoding="utf-8"))

    def test_complete_example_exports_evidence_and_references(self):
        package = build_package(self.study, self.review, check_complete=True)
        matrix = list(csv.DictReader(io.StringIO(package["claim-matrix.csv"])))
        self.assertEqual([row["relation"] for row in matrix], ["supports", "contextualizes"])
        self.assertEqual(matrix[0]["result_id"], "result-1")
        self.assertIn("@misc{source-1,", package["references.bib"])

    def test_missing_audit_fails_completion(self):
        self.review["audits"] = []
        with self.assertRaisesRegex(ValueError, "missing audit"):
            build_package(self.study, self.review, check_complete=True)

    def test_excluded_source_stays_in_csv_and_out_of_bibliography(self):
        self.review["screening"][0]["decision"] = "exclude"
        package = build_package(self.study, self.review)
        self.assertIn("exclude", package["references.csv"])
        self.assertEqual(package["references.bib"], "")
        with self.assertRaisesRegex(ValueError, "must be included"):
            build_package(self.study, self.review, check_complete=True)

    def test_open_claim_needs_gap_record(self):
        self.study["claims"][0].update(status="draft", links=[])
        self.review["audits"][0]["verdict"] = "open"
        with self.assertRaisesRegex(ValueError, "explicit evidence gaps"):
            build_package(self.study, self.review, check_complete=True)
        self.review["gaps"].append({
            "question": "Does it generalize?", "impact": "Limits transfer",
            "next_evidence": "Evaluate a held-out dataset",
        })
        package = build_package(self.study, self.review, check_complete=True)
        self.assertIn("claim-1", package["CLAIM_MATRIX.md"])
