import asyncio
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from mcp import Client
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from peoplesearch_mcp import build_server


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


class McpServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.http.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.http.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base, integration="peoplesearch-mcp/test")

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()

    def _run(self, fn):
        async def go():
            async with Client(build_server(self.client)) as c:
                return await fn(c)

        return asyncio.run(go())

    def test_lists_every_core_tool_with_the_core_schema(self):
        async def fn(c):
            return await c.list_tools()

        listed = self._run(fn).tools
        self.assertEqual([t.name for t in listed], [t.name for t in TOOLS])
        by_name = {t.name: t for t in listed}
        for spec in TOOLS:
            self.assertEqual(by_name[spec.name].description, spec.description)
            self.assertEqual(by_name[spec.name].input_schema, spec.parameters)

    def test_free_tool_answers(self):
        async def fn(c):
            return await c.call_tool("search_people", {"query": "CTOs in Berlin", "limit": 3})

        result = self._run(fn)
        self.assertFalse(result.is_error)
        self.assertEqual(json.loads(result.content[0].text)["total"], 42)
        self.assertEqual(_Handler.seen[-1]["body"], {"entity": "people", "query": "CTOs in Berlin", "limit": 3})

    def test_out_of_credits_carries_the_top_up_link(self):
        async def fn(c):
            return await c.call_tool("find_people_with_emails", {"query": "VP Sales at HubSpot"})

        result = self._run(fn)
        self.assertTrue(result.is_error)
        out = json.loads(result.content[0].text)
        self.assertEqual(out["status"], 402)
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")


if __name__ == "__main__":
    unittest.main()
