import asyncio
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from agents import FunctionTool, HostedMCPTool
from agents.tool_context import ToolContext
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from openai_agents_peoplesearch import INTEGRATION, MCP_URL, peoplesearch_hosted_mcp, peoplesearch_tools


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


def _invoke(tool: FunctionTool, args: dict) -> str:
    raw = json.dumps(args)
    ctx = ToolContext(context=None, tool_name=tool.name, tool_call_id="call_1", tool_arguments=raw)
    return asyncio.run(tool.on_invoke_tool(ctx, raw))


class OpenAIAgentsToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=f"http://127.0.0.1:{cls.server.server_address[1]}", integration=INTEGRATION)
        cls.tools = {t.name: t for t in peoplesearch_tools(client=cls.client)}

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_tools_mirror_the_core(self):
        self.assertEqual(list(self.tools), [t.name for t in TOOLS])
        for spec in TOOLS:
            tool = self.tools[spec.name]
            self.assertIsInstance(tool, FunctionTool)
            self.assertEqual(tool.description, spec.description)
            self.assertEqual(tool.params_json_schema, spec.parameters)
            self.assertFalse(tool.strict_json_schema)
        self.assertEqual([t.name for t in peoplesearch_tools(client=self.client, tools=["verify_email"])], ["verify_email"])

    def test_free_tool(self):
        out = json.loads(_invoke(self.tools["search_people"], {"query": "CTOs in Berlin", "limit": 3}))
        self.assertTrue(out["ok"])
        self.assertEqual(out["total"], 42)
        last = [s for s in _Handler.seen if s["path"] == "/api/v1/search"][-1]
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertIn("openai-agents-peoplesearch/", last["ua"])

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = json.loads(_invoke(self.tools["find_people_with_emails"], {"query": "VP Sales at HubSpot"}))
        self.assertFalse(out["ok"])
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")

    def test_bad_arguments_do_not_raise(self):
        tool = self.tools["search_people"]
        ctx = ToolContext(context=None, tool_name=tool.name, tool_call_id="c", tool_arguments="not json")
        out = json.loads(asyncio.run(tool.on_invoke_tool(ctx, "not json")))
        self.assertFalse(out["ok"])

    def test_hosted_mcp_config(self):
        tool = peoplesearch_hosted_mcp(api_key="sk_live_abc")
        self.assertIsInstance(tool, HostedMCPTool)
        cfg = tool.tool_config
        self.assertEqual(cfg["type"], "mcp")
        self.assertEqual(cfg["server_url"], MCP_URL)
        self.assertEqual(cfg["server_url"], "https://peoplesearch.im/api/mcp")
        self.assertEqual(cfg["headers"], {"Authorization": "Bearer sk_live_abc"})


if __name__ == "__main__":
    unittest.main()
