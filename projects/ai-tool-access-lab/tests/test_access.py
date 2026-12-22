import unittest
from access import Principal, call_tool, visible_tools

class AccessTests(unittest.TestCase):
    def setUp(self):
        self.a = Principal("demo-user-a", "org-a", frozenset({"service:read"}))
        self.b = Principal("demo-user-b", "org-b", frozenset({"service:read"}))

    def test_tenant_separation(self):
        self.assertEqual(call_tool(self.a, "get_service_status")["service"], "demo-a")
        self.assertEqual(call_tool(self.b, "get_service_status")["service"], "demo-b")

    def test_cannot_override_tenant(self):
        with self.assertRaises(ValueError):
            call_tool(self.a, "get_service_status", {"tenant":"org-b"})

    def test_no_identity(self):
        with self.assertRaises(PermissionError):
            call_tool(None, "get_service_status")

    def test_scope_required(self):
        p = Principal("demo-user", "org-a", frozenset())
        self.assertEqual(visible_tools(p), [])
        with self.assertRaises(PermissionError):
            call_tool(p, "get_service_status")

    def test_unknown_tenant(self):
        p = Principal("demo-user", "org-c", frozenset({"service:read"}))
        with self.assertRaises(PermissionError):
            call_tool(p, "get_service_status")

    def test_unknown_tool(self):
        with self.assertRaises(PermissionError):
            call_tool(self.a, "delete_service")

    def test_data_not_mutated(self):
        result = call_tool(self.a, "get_service_status")
        result["state"] = "tampered"
        self.assertEqual(call_tool(self.a, "get_service_status")["state"], "healthy")

if __name__ == "__main__":
    unittest.main()
