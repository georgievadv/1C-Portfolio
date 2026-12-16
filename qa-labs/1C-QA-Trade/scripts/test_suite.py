from pathlib import Path
import json
import unittest
from gherkin.parser import Parser

from model import RULES
from test_workflow import WorkflowChecks
from test_va_compatibility import VACompatibilityChecks

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "test_data/cases.json").read_text(encoding="utf-8-sig"))

class Checks(unittest.TestCase):
    def test_feature_syntax(self):
        files = sorted((ROOT / "features").rglob("*.feature"))
        self.assertTrue(files)
        for file in files:
            with self.subTest(file=file.name):
                self.assertIn("feature", Parser().parse(file.read_text(encoding="utf-8-sig")))

    def test_business_cases(self):
        count = 0
        for rule in DATA:
            for case in rule["cases"]:
                with self.subTest(rule=rule["key"], case=case["id"]):
                    actual = RULES[rule["key"]](*case["inputs"])
                    self.assertEqual(actual, case["expected"])
                    count += 1
        print(f"Reference model: {count} data cases checked")

    def test_fixture_coverage(self):
        self.assertEqual(set(RULES), {rule["key"] for rule in DATA})
        for rule in DATA:
            self.assertGreaterEqual(len(rule["cases"]), 6)
            self.assertEqual(len({case["id"] for case in rule["cases"]}), len(rule["cases"]))

if __name__ == "__main__":
    unittest.main(verbosity=2)
