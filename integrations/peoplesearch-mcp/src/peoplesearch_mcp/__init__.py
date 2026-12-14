"""PeopleSearch.im as a local (stdio) MCP server for hosts that launch Python servers.

The tools, their descriptions and their JSON schemas all come from the core ``peoplesearch.tools`` module, so this
server says exactly what every other PeopleSearch.im integration says. Run it with ``uvx peoplesearch-mcp``.
"""

from __future__ import annotations

import json
from typing import Any, List, Optional

import anyio
import anyio.to_thread
import mcp_types as types
from mcp.server import Server
from mcp.server.stdio import stdio_server
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS, run_tool, select_tools

__version__ = "0.1.0"
__all__ = ["build_server", "main", "__version__"]

INTEGRATION = f"peoplesearch-mcp/{__version__}"

INSTRUCTIONS = (
    "PeopleSearch.im: B2B people and company search plus verified work emails. Searching is free; unlocking a person "
    "costs 1 credit and their verified work email 1 more (refunded when none is found). When a tool answer carries "
    "top_up_url, the account is out of credits: give the user that link."
)


def _mcp_tools(names: Optional[List[str]] = None) -> List[types.Tool]:
    out: List[types.Tool] = []
    for spec in select_tools(names):
        out.append(
            types.Tool(
                name=spec.name,
                description=spec.description,
                input_schema=spec.parameters,
                annotations=None
                if spec.paid
                else types.ToolAnnotations(read_only_hint=True, open_world_hint=True),
            )
        )
    return out


def build_server(client: Optional[PeopleSearchClient] = None, tools: Optional[List[str]] = None) -> Server:
    """Build the MCP server. ``client`` defaults to one reading PEOPLESEARCH_API_KEY; ``tools`` limits the tools offered."""
    ps_client = client or PeopleSearchClient(integration=INTEGRATION)
    offered = _mcp_tools(tools)
    allowed = {t.name for t in offered}

    async def on_list_tools(ctx: Any, params: Any) -> types.ListToolsResult:
        return types.ListToolsResult(tools=offered)

    async def on_call_tool(ctx: Any, params: types.CallToolRequestParams) -> types.CallToolResult:
        if params.name not in allowed:
            text = json.dumps({"ok": False, "error": f"Unknown tool {params.name!r}. Known: {', '.join(sorted(allowed))}"})
            return types.CallToolResult(content=[types.TextContent(text=text)], is_error=True)
        arguments = dict(params.arguments or {})
        # The core client is blocking (urllib), so keep it off the event loop.
        text = await anyio.to_thread.run_sync(lambda: run_tool(params.name, arguments, ps_client))
        try:
            failed = json.loads(text).get("ok") is False
        except (ValueError, AttributeError):
            failed = False
        return types.CallToolResult(content=[types.TextContent(text=text)], is_error=failed)

    return Server(
        "peoplesearch",
        version=__version__,
        title="PeopleSearch.im",
        instructions=INSTRUCTIONS,
        website_url="https://peoplesearch.im",
        on_list_tools=on_list_tools,
        on_call_tool=on_call_tool,
    )


async def _serve() -> None:
    server = build_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> None:
    """Console entry point: serve over stdio until the host closes the connection."""
    anyio.run(_serve)
