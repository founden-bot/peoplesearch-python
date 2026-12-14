import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS
from smolagents import Tool
from smolagents.tools import validate_tool_arguments

from smolagents_peoplesearch import INTEGRATION, TOOL_CLASSES, get_tools


class _Handler(BaseHTTPRequestHandler):
    seen = []

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8")
        _Handler.seen.append({"path": self.path, "body": json.loads(raw) if raw else None, "ua": self.headers.get("User-Agent")})
        if self.path == "/api/v1/deliver":
            code, body = 402, {"error": "insufficient", "topUp": {"buyUrl": "https://peoplesearch.im/buy?t=x&pack=trial", "pricing": "https://peoplesearch.im/pricing"}}
        else:
            code, body = 200, {"ok": True, "total": 42}
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode("utf-8"))


class SmolagentsToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=f"http://127.0.0.1:{cls.server.server_address[1]}", integration=INTEGRATION)
        cls.tools = {t.name: t for t in get_tools(client=cls.client)}

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_tools_mirror_the_core(self):
        self.assertEqual(list(self.tools), [t.name for t in TOOLS])
        self.assertEqual(len(TOOL_CLASSES), len(TOOLS))
        for spec in TOOLS:
            tool = self.tools[spec.name]
            self.assertIsInstance(tool, Tool)
            self.assertEqual(tool.description, spec.description)
            self.assertEqual(set(tool.inputs), set(spec.properties))
            for key, entry in tool.inputs.items():
                self.assertEqual(bool(entry.get("nullable")), key not in spec.required)
        self.assertEqual([t.name for t in get_tools(client=self.client, tools=["verify_email"])], ["verify_email"])

    def test_free_tool_through_call(self):
        tool = self.tools["search_people"]
        validate_tool_arguments(tool, {"query": "CTOs in Berlin"})
        out = json.loads(tool(query="CTOs in Berlin", limit=3))
        self.assertTrue(out["ok"])
        self.assertEqual(out["total"], 42)
        last = [s for s in _Handler.seen if s["path"] == "/api/v1/search"][-1]
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertIn("smolagents-peoplesearch/", last["ua"])

    def test_optional_inputs_can_be_omitted_or_null(self):
        out = json.loads(self.tools["search_people"](query="CFOs in Paris", limit=None))
        self.assertTrue(out["ok"])

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = json.loads(self.tools["find_people_with_emails"](query="VP Sales at HubSpot"))
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")

    def test_tool_without_inputs(self):
        self.assertEqual(self.tools["check_credits"].inputs, {})


if __name__ == "__main__":
    unittest.main()
