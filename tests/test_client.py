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
            {"tool": "work-email-finder", "input": {"firstname": "Jane", "lastname": "Smith", "companyOrDomain": "stripe.com"}},
        )

    def test_openai_tool_dispatch(self):
        self.assertEqual(len(OPENAI_TOOLS), 5)
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        client.run_openai_tool("verify_email", {"email": "contact@stripe.com"})
        self.assertEqual(
            _MockHandler.last_request["body"],
            {"tool": "email-verifier", "input": {"email": "contact@stripe.com"}},
        )

    def test_error_raises_structured_exception(self):
        client = PeopleSearchClient(api_key="sk_sift_test", base_url=self.base_url)
        with self.assertRaises(PeopleSearchError) as ctx:
            client._request("GET", "/api/v1/error")
        self.assertEqual(ctx.exception.status_code, 402)
        self.assertIn("Insufficient credits", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
