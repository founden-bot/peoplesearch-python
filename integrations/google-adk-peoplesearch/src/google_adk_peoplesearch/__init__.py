"""PeopleSearch.im tools for Google's Agent Development Kit (ADK).

    from google.adk.agents import Agent
    from google_adk_peoplesearch import get_tools

    agent = Agent(name="researcher", model="<your model>", instruction="...", tools=get_tools())

Each tool is an ADK ``BaseTool`` whose function declaration is the core JSON schema from ``peoplesearch.tools.TOOLS``
(sent as ``parameters_json_schema``) and whose ``run_async`` calls the core ``run_tool``. Names, descriptions and
schemas come only from the core.
"""

from __future__ import annotations

import asyncio
import copy
from typing import Any, Dict, List, Optional, Sequence

from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool_dict, select_tools

__version__ = "0.1.0"
INTEGRATION = f"google-adk-peoplesearch/{__version__}"

__all__ = ["PeopleSearchTool", "get_tools", "__version__"]


def _declaration_schema(parameters: Dict[str, Any]) -> Dict[str, Any]:
    """A copy of the core schema for the Gemini function declaration.

    Gemini's function declarations do not need ``additionalProperties`` or an empty ``required`` list, so those are
    dropped from the copy. The core still validates the arguments it receives.
    """

    def clean(node: Any) -> Any:
        if isinstance(node, dict):
            return {k: clean(v) for k, v in node.items() if k != "additionalProperties" and not (k == "required" and v == [])}
        if isinstance(node, list):
            return [clean(v) for v in node]
        return node

    return clean(copy.deepcopy(parameters))


class PeopleSearchTool(BaseTool):
    """One PeopleSearch.im tool, built from a core ``ToolSpec``."""

    def __init__(self, spec: ToolSpec, client: PeopleSearchClient) -> None:
        super().__init__(name=spec.name, description=spec.description)
        self._spec = spec
        self._client = client

    def _get_declaration(self) -> Optional[types.FunctionDeclaration]:
        return types.FunctionDeclaration(
            name=self._spec.name,
            description=self._spec.description,
            parameters_json_schema=_declaration_schema(self._spec.parameters),
        )

    async def run_async(self, *, args: Dict[str, Any], tool_context: ToolContext) -> Dict[str, Any]:
        # The client uses blocking urllib, so run it off the event loop. The result is a dict (ADK's function
        # response); failures come back as {"ok": False, ...} and out-of-credits carries "top_up_url".
        return await asyncio.to_thread(run_tool_dict, self._spec.name, dict(args or {}), self._client)


def get_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[Sequence[str]] = None,
) -> List[PeopleSearchTool]:
    """PeopleSearch.im tools for ``Agent(tools=get_tools())``.

    ``api_key`` defaults to the PEOPLESEARCH_API_KEY environment variable; ``tools`` limits which tools are returned.
    """
    ps_client = client or PeopleSearchClient(api_key=api_key, integration=INTEGRATION)
    return [PeopleSearchTool(spec, ps_client) for spec in select_tools(list(tools) if tools else None)]
