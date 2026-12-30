import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS, openai_tool_schemas, run_tool, run_tool_dict, select_tools


class _Handler(BaseHTTPRequestHandler):
    seen = []

    def log_message(self, format, *args):
        pass

    def _reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode("utf-8"))

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8")
        body = json.loads(raw) if raw else None
        _Handler.seen.append({"path": self.path, "body": body, "ua": self.headers.get("User-Agent")})
        if self.path == "/api/v1/deliver":
            return self._reply(402, {"ok": False, "error": "insufficient", "message": "Not enough credits.",
                                     "topUp": {"message": "This account has no credits left.", "pricing": "https://peoplesearch.im/pricing",
                                               "buyUrl": "https://peoplesearch.im/buy?t=abc&pack=trial"}})
        return self._reply(200, {"ok": True, "total": 42, "echo": body})

    def do_GET(self):
        _Handler.seen.append({"path": self.path, "body": None, "ua": self.headers.get("User-Agent")})
        if self.path.startswith("/api/v1/credits"):
            return self._reply(401, {"error": "unauthorized"})
        return self._reply(200, {"ok": True})


class ToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base, integration="unit-test/1.0")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_every_tool_has_a_valid_schema(self):
        names = [t.name for t in TOOLS]
        self.assertEqual(len(names), len(set(names)))
        for t in TOOLS:
            self.assertEqual(t.parameters["type"], "object")
            for r in t.required:
                self.assertIn(r, t.parameters["properties"])
        self.assertEqual(len(openai_tool_schemas()), len(TOOLS))

    def test_search_maps_arguments_and_tags_the_integration(self):
        out = json.loads(run_tool("search_people", {"query": "CTOs in Berlin", "limit": 3}, self.client))
        self.assertTrue(out["ok"])
        last = _Handler.seen[-1]
        self.assertEqual(last["path"], "/api/v1/search")
        self.assertEqual(last["body"], {"entity": "people", "query": "CTOs in Berlin", "limit": 3})
        self.assertIn("unit-test/1.0", last["ua"])

    def test_out_of_credits_hands_the_agent_the_top_up_link(self):
        out = run_tool_dict("find_people_with_emails", {"query": "VP Sales at HubSpot"}, self.client)
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=abc&pack=trial")
        self.assertIn("https://peoplesearch.im/buy?t=abc&pack=trial", out["action"])

    def test_missing_key_points_to_a_free_key(self):
        out = run_tool_dict("check_credits", {}, self.client)
        self.assertEqual(out["status"], 401)
        self.assertIn("peoplesearch.im/developers", out["action"])

    def test_missing_argument_and_unknown_tool_never_raise(self):
        self.assertIn("Missing", run_tool_dict("find_work_email", {"first_name": "Ada"}, self.client)["error"])
        self.assertIn("Unknown tool", run_tool_dict("nope", {}, self.client)["error"])
        with self.assertRaises(ValueError):
            select_tools(["nope"])

    def test_company_batch_and_hiring_manager_tools(self):
        out = json.loads(
            run_tool(
                "find_people_at_companies",
                {"companies": ["stripe.com", "linear.app"], "who": "Head of Sales", "per_company": 2, "with_email": True},
                self.client,
            )
        )
        self.assertTrue(out["ok"])
        last = _Handler.seen[-1]
        self.assertEqual(last["path"], "/api/v1/companies/people")
        self.assertEqual(
            last["body"],
            {"companies": ["stripe.com", "linear.app"], "who": "Head of Sales", "perCompany": 2, "withEmail": True},
        )

        hm = json.loads(
            run_tool("find_hiring_manager", {"job": "Staff Engineer", "company": "Linear"}, self.client)
        )
        self.assertTrue(hm["ok"])
        last_hm = _Handler.seen[-1]
        self.assertEqual(last_hm["path"], "/api/v1/hiring-manager")
        self.assertEqual(last_hm["body"], {"job": "Staff Engineer", "company": "Linear"})


if __name__ == "__main__":
    unittest.main()
