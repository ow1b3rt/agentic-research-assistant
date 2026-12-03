import json
from pathlib import Path
import unittest

from scripts.validate import validate


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "study.json"


class StudyValidationTests(unittest.TestCase):
    def setUp(self):
        self.study = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example(self):
        validate(self.study)

    def test_duplicate_id(self):
        self.study["claims"].append(self.study["claims"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate claims ID"):
            validate(self.study)

    def test_missing_experiment(self):
        self.study["experiments"] = []
        with self.assertRaisesRegex(ValueError, "unknown experiment"):
            validate(self.study)

    def test_missing_evidence(self):
        self.study["evidence"] = self.study["evidence"][:1]
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            validate(self.study)

    def test_candidate_source_cannot_support_reviewed_claim(self):
        self.study["sources"][0]["status"] = "candidate"
        self.study["claims"][0]["links"] = [
            {"evidence_id": "evidence-1", "relation": "supports"}
        ]
        with self.assertRaisesRegex(ValueError, "reviewed claims need"):
            validate(self.study)

    def test_contradiction_alone_does_not_support_reviewed_claim(self):
        self.study["claims"][0]["links"][0]["relation"] = "contradicts"
        with self.assertRaisesRegex(ValueError, "reviewed claims need"):
            validate(self.study)
