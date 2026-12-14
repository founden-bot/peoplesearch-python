import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from haystack.tools import Tool, Toolset
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from peoplesearch_haystack import PeopleSearchToolset, get_tools

TOP_UP = "https://peoplesearch.im/buy?t=x&pack=trial"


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
        _Handler.seen.append({"path": self.path, "body": body})
        if self.path == "/api/v1/deliver":
            return self._reply(
                402,
                {"error": "insufficient", "topUp": {"buyUrl": TOP_UP, "pricing": "https://peoplesearch.im/pricing"}},
            )
        return self._reply(200, {"ok": True, "total": 42, "echo": body})

    def do_GET(self):
        _Handler.seen.append({"path": self.path, "body": None})
        return self._reply(200, {"ok": True})


class HaystackToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base)
        cls.tools = {t.name: t for t in get_tools(client=cls.client)}

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_one_tool_per_core_tool_with_core_text(self):
        self.assertEqual(list(self.tools), [s.name for s in TOOLS])
        for spec in TOOLS:
            tool = self.tools[spec.name]
            self.assertIsInstance(tool, Tool)
            self.assertEqual(tool.description, spec.description)
            self.assertEqual(tool.parameters, spec.parameters)

    def test_toolset(self):
        toolset = PeopleSearchToolset(client=self.client)
        self.assertIsInstance(toolset, Toolset)
        self.assertEqual([t.name for t in toolset], [s.name for s in TOOLS])
        self.assertIn("search_people", toolset)
        subset = PeopleSearchToolset(client=self.client, tools=["verify_email"])
        self.assertEqual([t.name for t in subset], ["verify_email"])
        restored = PeopleSearchToolset.from_dict(subset.to_dict())
        self.assertEqual([t.name for t in restored], ["verify_email"])

    def test_free_tool_through_invoke(self):
        out = json.loads(self.tools["search_people"].invoke(query="CTOs in Berlin", limit=3))
        self.assertTrue(out["ok"])
        self.assertEqual(out["total"], 42)
        last = _Handler.seen[-1]
        self.assertEqual(last["path"], "/api/v1/search")
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertEqual(last["body"]["limit"], 3)

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = json.loads(self.tools["find_people_with_emails"].invoke(query="VP Sales at HubSpot", count=2))
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], TOP_UP)


if __name__ == "__main__":
    unittest.main()
