import json
import unittest
from pathlib import Path
from gate import evaluate

class ReleaseGateTests(unittest.TestCase):
    def load(self, name):
        return json.loads((Path(__file__).parents[1] / "fixtures" / name).read_text())

    def test_pass(self):
        self.assertEqual(evaluate(self.load("passed-scan.json")), [])

    def test_fail(self):
        self.assertEqual(evaluate(self.load("failed-scan.json")), [("demo-app", "DEMO-HIGH-1", "demo-package", "HIGH")])

    def test_missing_scan(self):
        with self.assertRaises(ValueError):
            evaluate({"SchemaVersion":2,"Results":[]})

    def test_unknown_severity(self):
        data = self.load("failed-scan.json")
        data["Results"][0]["Vulnerabilities"][0]["Severity"] = "UNKNOWN"
        self.assertEqual(evaluate(data)[0][-1], "UNKNOWN")

    def test_no_duplicate(self):
        data = self.load("failed-scan.json")
        data["Results"] *= 2
        self.assertEqual(len(evaluate(data)), 1)

if __name__ == "__main__":
    unittest.main()
