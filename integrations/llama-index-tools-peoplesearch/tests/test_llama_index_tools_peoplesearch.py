import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from llama_index.core.tools.tool_spec.base import BaseToolSpec
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from llama_index.tools.peoplesearch import PeopleSearchToolSpec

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


class LlamaIndexToolSpecTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base)
        cls.tools = {t.metadata.name: t for t in PeopleSearchToolSpec(client=cls.client).to_tool_list()}

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_is_a_tool_spec_with_one_tool_per_core_tool(self):
        self.assertIsInstance(PeopleSearchToolSpec(client=self.client), BaseToolSpec)
        self.assertEqual(list(self.tools), [s.name for s in TOOLS])
        for spec in TOOLS:
            self.assertEqual(self.tools[spec.name].metadata.description, spec.description)

    def test_schema_marks_required_arguments(self):
        params = self.tools["search_people"].metadata.get_parameters_dict()
        self.assertEqual(params["required"], ["query"])
        self.assertIn("limit", params["properties"])

    def test_tool_selection(self):
        spec = PeopleSearchToolSpec(client=self.client, tools=["verify_email"])
        self.assertEqual([t.metadata.name for t in spec.to_tool_list()], ["verify_email"])

    def test_free_tool_through_call(self):
        out = self.tools["search_people"].call(query="CTOs in Berlin", limit=3)
        data = json.loads(out.content)
        self.assertTrue(data["ok"])
        self.assertEqual(data["total"], 42)
        last = _Handler.seen[-1]
        self.assertEqual(last["path"], "/api/v1/search")
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertEqual(last["body"]["limit"], 3)

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = self.tools["find_people_with_emails"].call(query="VP Sales at HubSpot", count=2)
        data = json.loads(out.content)
        self.assertFalse(data["ok"])
        self.assertEqual(data["status"], 402)
        self.assertEqual(data["top_up_url"], TOP_UP)


if __name__ == "__main__":
    unittest.main()
