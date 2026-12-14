import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from agno.tools.function import FunctionCall
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS

from agno_peoplesearch import PeopleSearchTools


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


class AgnoToolkitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.http.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{cls.http.server_address[1]}"
        cls.client = PeopleSearchClient(api_key="sk_test", base_url=base, integration="agno-peoplesearch/test")
        cls.toolkit = PeopleSearchTools(client=cls.client)

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()

    def test_registers_every_core_tool_with_the_core_schema(self):
        functions = self.toolkit.get_functions()
        self.assertEqual(list(functions), [t.name for t in TOOLS])
        for spec in TOOLS:
            self.assertEqual(functions[spec.name].description, spec.description)
            self.assertEqual(functions[spec.name].parameters, spec.parameters)

    def test_include_tools_filters(self):
        kit = PeopleSearchTools(client=self.client, include_tools=["search_people", "check_credits"])
        self.assertEqual(sorted(kit.get_functions()), ["check_credits", "search_people"])

    def test_free_tool_runs_through_agno_function_call(self):
        fn = self.toolkit.get_functions()["search_people"]
        result = FunctionCall(function=fn, arguments={"query": "CTOs in Berlin", "limit": 3}).execute()
        self.assertEqual(result.status, "success")
        self.assertEqual(json.loads(result.result)["total"], 42)
        self.assertEqual(_Handler.seen[-1]["body"], {"entity": "people", "query": "CTOs in Berlin", "limit": 3})

    def test_out_of_credits_carries_the_top_up_link(self):
        fn = self.toolkit.get_functions()["find_people_with_emails"]
        result = FunctionCall(function=fn, arguments={"query": "VP Sales at HubSpot"}).execute()
        self.assertEqual(result.status, "success")
        out = json.loads(result.result)
        self.assertFalse(out["ok"])
        self.assertEqual(out["top_up_url"], "https://peoplesearch.im/buy?t=x&pack=trial")


if __name__ == "__main__":
    unittest.main()
