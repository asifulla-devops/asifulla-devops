import copy
import json
import unittest
from pathlib import Path
from policy import validate

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((Path(__file__).parents[1] / "fixtures/deployment.json").read_text())

    def pod(self):
        return self.doc["spec"]["template"]["spec"]

    def test_valid(self):
        self.assertEqual(validate(self.doc), [])

    def test_privileged(self):
        self.pod()["containers"][0]["securityContext"]["privileged"] = True
        self.assertIn("api: privileged forbidden", validate(self.doc))

    def test_limits(self):
        del self.pod()["containers"][0]["resources"]["limits"]["memory"]
        self.assertIn("api: limits.memory required", validate(self.doc))

    def test_missing_probe(self):
        del self.pod()["containers"][0]["readinessProbe"]
        self.assertIn("api: readinessProbe required", validate(self.doc))

    def test_host_namespace(self):
        self.pod()["hostNetwork"] = True
        self.assertIn("hostNetwork is prohibited", validate(self.doc))

    def test_single_replica(self):
        self.doc["spec"]["replicas"] = 1
        self.assertIn("at least two replicas", validate(self.doc))

if __name__ == "__main__":
    unittest.main()
