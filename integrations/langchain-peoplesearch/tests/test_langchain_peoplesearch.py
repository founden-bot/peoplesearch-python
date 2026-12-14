import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from langchain_core.tools import BaseTool, BaseToolkit
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from langchain_peoplesearch import PeopleSearchToolkit, get_tools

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
        _Handler.seen.append({"path": self.path, "body": body, "ua": self.headers.get("User-Agent")})
        if self.path == "/api/v1/deliver":
            return self._reply(
                402,
                {"error": "insufficient", "topUp": {"buyUrl": TOP_UP, "pricing": "https://peoplesearch.im/pricing"}},
            )
        return self._reply(200, {"ok": True, "total": 42, "echo": body})

    def do_GET(self):
        _Handler.seen.append({"path": self.path, "body": None, "ua": self.headers.get("User-Agent")})
        return self._reply(200, {"ok": True})


class LangChainToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_one_tool_per_core_tool_with_core_text(self):
        tools = get_tools(client=self.client)
        self.assertEqual([t.name for t in tools], [s.name for s in TOOLS])
        for tool, spec in zip(tools, TOOLS):
            self.assertIsInstance(tool, BaseTool)
            self.assertEqual(tool.description, spec.description)

    def test_toolkit_is_a_base_toolkit_and_selects_tools(self):
        kit = PeopleSearchToolkit(client=self.client, tools=["search_people", "verify_email"])
        self.assertIsInstance(kit, BaseToolkit)
        self.assertEqual([t.name for t in kit.get_tools()], ["search_people", "verify_email"])

    def test_unknown_tool_name_raises(self):
        with self.assertRaises(ValueError):
            get_tools(client=self.client, tools=["nope"])

    def test_free_tool_through_invoke(self):
        tool = {t.name: t for t in get_tools(client=self.client)}["search_people"]
        out = json.loads(tool.invoke({"query": "CTOs in Berlin", "limit": 3}))
        self.assertTrue(out["ok"])
        self.assertEqual(out["total"], 42)
        last = _Handler.seen[-1]
        self.assertEqual(last["path"], "/api/v1/search")
        self.assertEqual(last["body"]["query"], "CTOs in Berlin")
        self.assertEqual(last["body"]["limit"], 3)

    def test_paid_tool_out_of_credits_returns_top_up_link(self):
        tool = {t.name: t for t in get_tools(client=self.client)}["find_people_with_emails"]
        out = json.loads(tool.invoke({"query": "VP Sales at HubSpot", "count": 2}))
        self.assertFalse(out["ok"])
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], TOP_UP)

    def test_default_client_tags_the_integration(self):
        tools = get_tools(api_key="sk_test")
        self.assertEqual(len(tools), len(TOOLS))
        from langchain_peoplesearch.toolkit import _make_client

        self.assertIn("langchain-peoplesearch/0.1.0", _make_client("sk_test").user_agent)


if __name__ == "__main__":
    unittest.main()
