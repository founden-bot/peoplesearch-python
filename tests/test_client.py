import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from peoplesearch import OPENAI_TOOLS, PeopleSearchClient, PeopleSearchError


class _MockHandler(BaseHTTPRequestHandler):
    last_request = {}

    def log_message(self, format, *args):
        pass

    def _handle(self, method):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        _MockHandler.last_request = {
            "method": method,
            "path": self.path,
            "auth": self.headers.get("Authorization"),
            "ua": self.headers.get("User-Agent"),
            "body": json.loads(raw) if raw else None,
        }
        if self.path == "/api/v1/error":
            self.send_response(402)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Insufficient credits"}).encode("utf-8"))
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"ok": True, "path": self.path, "echo": _MockHandler.last_request["body"]}).encode("utf-8"))

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


class PeopleSearchClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _MockHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_search_people(self):
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        res = client.search_people("CTOs in Berlin", limit=5)
        self.assertTrue(res["ok"])
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/search")
        self.assertEqual(_MockHandler.last_request["auth"], "Bearer sk_sift_test")
        self.assertEqual(_MockHandler.last_request["body"], {"entity": "people", "query": "CTOs in Berlin", "limit": 5})

    def test_find_work_email(self):
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        client.find_work_email("Jane", "Smith", "stripe.com")
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/tools")
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"tool": "work-email-finder", "input": {"firstname": "Jane", "lastname": "Smith", "domainOrCompany": "stripe.com"}},
        )

    def test_openai_tool_dispatch(self):
        self.assertEqual(len(OPENAI_TOOLS), 6)
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        client.run_openai_tool("verify_email", {"email": "contact@stripe.com"})
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"tool": "email-verifier", "input": {"email": "contact@stripe.com"}},
        )
        client.run_openai_tool(
            "find_people_at_companies",
            {"companies": ["stripe.com", "linear.app"], "who": "VP Sales", "per_company": 2, "with_email": True},
        )
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/companies/people")
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"companies": ["stripe.com", "linear.app"], "who": "VP Sales", "perCompany": 2, "withEmail": True},
        )

    def test_q1_batch_hiring_manager_and_account_endpoints(self):
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        client.search_people("Head of Sales", limit=5, pay_past_free=True, reference="run-1")
        self.assertEqual(_MockHandler.last_request["ua"], "peoplesearch-python/0.5.0")
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"entity": "people", "query": "Head of Sales", "limit": 5, "payPastFree": True, "reference": "run-1"},
        )

        client.people_at_companies(["stripe.com"], who="CTO", per_company=1, with_email=True)
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/companies/people")
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"companies": ["stripe.com"], "who": "CTO", "perCompany": 1, "withEmail": True},
        )

        client.find_hiring_manager(job="Staff Engineer", company="Linear", site="linear.app")
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/hiring-manager")
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"job": "Staff Engineer", "company": "Linear", "site": "linear.app"},
        )

        client.usage(since="2026-12-01", limit=20, page=2)
        self.assertEqual(_MockHandler.last_request["method"], "GET")
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/usage?since=2026-12-01&limit=20&page=2")

        client.check_removals([{"email": "jane@stripe.com"}])
        self.assertEqual(_MockHandler.last_request["path"], "/api/v1/removals/check")
        self.assertEqual(_MockHandler.last_request["body"], {"people": [{"email": "jane@stripe.com"}]})

    def test_error_raises_structured_exception(self):
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        with self.assertRaises(PeopleSearchError) as ctx:
            client._request("GET", "/api/v1/error")
        self.assertEqual(ctx.exception.status_code, 402)
        self.assertIn("Insufficient credits", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
