import asyncio
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from google.adk.models.llm_request import LlmRequest
from google.adk.tools.base_tool import BaseTool
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from google_adk_peoplesearch import INTEGRATION, get_tools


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


class GoogleADKToolsTest(unittest.TestCase):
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
        for spec in TOOLS:
            tool = self.tools[spec.name]
            self.assertIsInstance(tool, BaseTool)
            decl = tool._get_declaration()
            self.assertEqual(decl.name, spec.name)
            self.assertEqual(decl.description, spec.description)
            self.assertEqual(set(decl.parameters_json_schema.get("properties", {})), set(spec.properties))
            self.assertEqual(decl.parameters_json_schema.get("required", []), spec.required)
        self.assertEqual([t.name for t in get_tools(client=self.client, tools=["verify_email"])], ["verify_email"])

    def test_tools_register_on_an_llm_request(self):
        request = LlmRequest()
        request.append_tools(list(self.tools.values()))
        declared = [d.name for t in request.config.tools for d in t.function_declarations]
        self.assertEqual(declared, [t.name for t in TOOLS])

    def test_free_tool(self):
        out = asyncio.run(self.tools["search_people"].run_async(args={"query": "CTOs in Berlin", "limit": 3}, tool_context=None))
        self.assertTrue(out["ok"])
        self.assertEqual(out["total"], 42)
        last = [s for s in _Handler.seen if s["path"] == "/api/v1/search"][-1]
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertIn("google-adk-peoplesearch/", last["ua"])

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = asyncio.run(self.tools["find_people_with_emails"].run_async(args={"query": "VP Sales at HubSpot"}, tool_context=None))
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")


if __name__ == "__main__":
    unittest.main()
