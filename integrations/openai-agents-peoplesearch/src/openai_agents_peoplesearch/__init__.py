"""PeopleSearch.im tools for the OpenAI Agents SDK.

    from agents import Agent
    from openai_agents_peoplesearch import peoplesearch_tools

    agent = Agent(name="Researcher", model="<your model>", tools=peoplesearch_tools())

Or let OpenAI call the remote MCP server for you:

    from openai_agents_peoplesearch import peoplesearch_hosted_mcp
    agent = Agent(name="Researcher", model="<your model>", tools=[peoplesearch_hosted_mcp()])

The tool names, descriptions and JSON schemas come from the core ``peoplesearch`` package (``peoplesearch.tools.TOOLS``).
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any, List, Optional, Sequence

from agents import FunctionTool, HostedMCPTool
from agents.tool_context import ToolContext
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

__version__ = "0.1.0"
INTEGRATION = f"openai-agents-peoplesearch/{__version__}"
MCP_URL = "https://peoplesearch.im/api/mcp"

__all__ = ["peoplesearch_tools", "peoplesearch_hosted_mcp", "MCP_URL", "__version__"]


def _function_tool(spec: ToolSpec, client: PeopleSearchClient) -> FunctionTool:
    async def on_invoke_tool(ctx: ToolContext[Any], arguments: str) -> str:
        try:
            args = json.loads(arguments) if arguments and arguments.strip() else {}
        except ValueError:
            return json.dumps({"ok": False, "error": "The tool arguments were not valid JSON."})
        if not isinstance(args, dict):
            return json.dumps({"ok": False, "error": "The tool arguments must be a JSON object."})
        # The client uses blocking urllib, so run it off the event loop.
        return await asyncio.to_thread(run_tool, spec.name, args, client)

    return FunctionTool(
        name=spec.name,
        description=spec.description,
        params_json_schema=spec.parameters,
        on_invoke_tool=on_invoke_tool,
        # The core schemas have optional properties, which OpenAI's strict mode does not allow.
        strict_json_schema=False,
    )


def peoplesearch_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[Sequence[str]] = None,
) -> List[FunctionTool]:
    """OpenAI Agents SDK ``FunctionTool`` objects for ``Agent(tools=...)``.

    ``api_key`` defaults to the PEOPLESEARCH_API_KEY environment variable; ``tools`` limits which tools are returned.
    """
    ps_client = client or PeopleSearchClient(api_key=api_key, integration=INTEGRATION)
    return [_function_tool(spec, ps_client) for spec in select_tools(list(tools) if tools else None)]


def peoplesearch_hosted_mcp(
    api_key: Optional[str] = None,
    require_approval: str = "never",
    server_label: str = "peoplesearch",
    allowed_tools: Optional[Sequence[str]] = None,
) -> HostedMCPTool:
    """A ``HostedMCPTool`` pointed at PeopleSearch.im's remote MCP server (OpenAI's servers call it for the agent).

    The API key (argument or PEOPLESEARCH_API_KEY) is sent as a Bearer header. ``require_approval`` is passed to the
    Responses API MCP tool config ("never" lets the model call tools without asking; "always" pauses for approval).
    """
    key = (api_key if api_key is not None else os.environ.get("PEOPLESEARCH_API_KEY", "")).strip()
    config: dict = {
        "type": "mcp",
        "server_label": server_label,
        "server_url": MCP_URL,
        "require_approval": require_approval,
    }
    if key:
        config["headers"] = {"Authorization": f"Bearer {key}"}
    if allowed_tools:
        config["allowed_tools"] = list(allowed_tools)
    return HostedMCPTool(tool_config=config)  # type: ignore[arg-type]
