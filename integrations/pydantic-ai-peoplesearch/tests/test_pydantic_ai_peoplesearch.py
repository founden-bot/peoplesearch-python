import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS
from pydantic_ai import Agent
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from pydantic_ai_peoplesearch import peoplesearch_toolset, peoplesearch_tools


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


def _run_tool_via_agent(toolset, tool_name, args):
    """Run an Agent whose model calls one tool, and return that tool's return content."""

    def model(messages, info):
        if any(isinstance(p, ToolReturnPart) for m in messages for p in getattr(m, "parts", [])):
            return ModelResponse(parts=[TextPart("done")])
        return ModelResponse(parts=[ToolCallPart(tool_name, args)])

    agent = Agent(FunctionModel(model), toolsets=[toolset])
    result = agent.run_sync("go")
    for m in result.all_messages():
        for p in getattr(m, "parts", []):
            if isinstance(p, ToolReturnPart):
                return p.content
    raise AssertionError("tool was not called")


class PydanticAIToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=cls.base)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_tools_mirror_the_core(self):
        tools = peoplesearch_tools(client=self.client)
        self.assertEqual([t.name for t in tools], [t.name for t in TOOLS])
        for tool, spec in zip(tools, TOOLS):
            self.assertEqual(tool.description, spec.description)
            self.assertEqual(tool.tool_def.parameters_json_schema, spec.parameters)
        self.assertEqual([t.name for t in peoplesearch_tools(client=self.client, tools=["verify_email"])], ["verify_email"])

    def test_free_tool_through_the_agent(self):
        out = _run_tool_via_agent(peoplesearch_toolset(client=self.client), "search_people", {"query": "CTOs in Berlin", "limit": 3})
        self.assertTrue(json.loads(out)["ok"])
        self.assertEqual(json.loads(out)["total"], 42)
        last = [s for s in _Handler.seen if s["path"] == "/api/v1/search"][-1]
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        out = json.loads(_run_tool_via_agent(peoplesearch_toolset(client=self.client), "find_people_with_emails", {"query": "VP Sales at HubSpot"}))
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")

    def test_tools_list_also_works(self):
        out = _run_tool_via_agent_tools(peoplesearch_tools(client=self.client))
        self.assertTrue(json.loads(out)["ok"])


def _run_tool_via_agent_tools(tools):
    def model(messages, info):
        if any(isinstance(p, ToolReturnPart) for m in messages for p in getattr(m, "parts", [])):
            return ModelResponse(parts=[TextPart("done")])
        return ModelResponse(parts=[ToolCallPart("search_companies", {"query": "fintechs in Berlin"})])

    result = Agent(FunctionModel(model), tools=tools).run_sync("go")
    for m in result.all_messages():
        for p in getattr(m, "parts", []):
            if isinstance(p, ToolReturnPart):
                return p.content
    raise AssertionError("tool was not called")


if __name__ == "__main__":
    unittest.main()
