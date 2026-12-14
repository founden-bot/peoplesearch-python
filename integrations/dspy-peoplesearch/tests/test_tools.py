import asyncio
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import dspy
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from dspy_peoplesearch import get_tools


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
            return self._reply(402, {"error": "insufficient", "topUp": {"buyUrl": "https://peoplesearch.im/buy?t=x&pack=trial", "pricing": "https://peoplesearch.im/pricing"}})
        return self._reply(200, {"ok": True, "total": 42})

    def do_GET(self):
        return self._reply(200, {"ok": True})


class DspyToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.http.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.http.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base, integration="dspy-peoplesearch/test")
        cls.tools = {t.name: t for t in get_tools(client=cls.client)}

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()

    def test_one_tool_per_core_tool_from_the_core_schema(self):
        self.assertEqual(list(self.tools), [t.name for t in TOOLS])
        for spec in TOOLS:
            tool = self.tools[spec.name]
            self.assertIsInstance(tool, dspy.Tool)
            self.assertEqual(tool.desc, spec.description)
            self.assertEqual(set(tool.args), set(spec.properties))
            required = [k for k, v in tool.args.items() if "default" not in v]
            self.assertEqual(sorted(required), sorted(spec.required))

    def test_names_filter(self):
        self.assertEqual([t.name for t in get_tools(["search_people"], client=self.client)], ["search_people"])

    def test_react_accepts_the_tools(self):
        agent = dspy.ReAct("request -> answer", tools=list(self.tools.values()))
        for name in self.tools:
            self.assertIn(name, agent.tools)

    def test_free_tool_runs_through_dspy_tool_call(self):
        out = self.tools["search_people"](query="CTOs in Berlin", limit=3)
        self.assertEqual(json.loads(out)["total"], 42)
        self.assertEqual(_Handler.seen[-1]["body"], {"entity": "people", "query": "CTOs in Berlin", "limit": 3})

    def test_out_of_credits_carries_the_top_up_link_async(self):
        out = asyncio.run(self.tools["find_people_with_emails"].acall(query="VP Sales at HubSpot"))
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertEqual(data["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")


if __name__ == "__main__":
    unittest.main()
