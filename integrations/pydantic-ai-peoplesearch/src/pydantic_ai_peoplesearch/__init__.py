"""PeopleSearch.im tools for PydanticAI.

    from pydantic_ai import Agent
    from pydantic_ai_peoplesearch import peoplesearch_toolset

    agent = Agent("<your model>", toolsets=[peoplesearch_toolset()])

The tool names, descriptions and JSON schemas come from the core ``peoplesearch`` package (``peoplesearch.tools.TOOLS``);
this module only hands them to PydanticAI.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional, Sequence

from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools
from pydantic_ai import FunctionToolset, Tool

__version__ = "0.1.0"
INTEGRATION = f"pydantic-ai-peoplesearch/{__version__}"

__all__ = ["peoplesearch_tools", "peoplesearch_toolset", "__version__"]


def _make_function(name: str, client: PeopleSearchClient) -> Callable[..., str]:
    def call(**kwargs: Any) -> str:
        return run_tool(name, kwargs, client)

    call.__name__ = name
    return call


def _tool(spec: ToolSpec, client: PeopleSearchClient) -> Tool[Any]:
    # from_schema keeps the core JSON schema as-is and skips pydantic validation; run_tool checks required arguments.
    return Tool.from_schema(
        function=_make_function(spec.name, client),
        name=spec.name,
        description=spec.description,
        json_schema=spec.parameters,
    )


def peoplesearch_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[Sequence[str]] = None,
) -> List[Tool[Any]]:
    """PydanticAI ``Tool`` objects for ``Agent(..., tools=[...])``.

    ``api_key`` defaults to the PEOPLESEARCH_API_KEY environment variable; ``tools`` limits which tools are returned.
    """
    ps_client = client or PeopleSearchClient(api_key=api_key, integration=INTEGRATION)
    return [_tool(spec, ps_client) for spec in select_tools(list(tools) if tools else None)]


def peoplesearch_toolset(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[Sequence[str]] = None,
) -> FunctionToolset[Any]:
    """A PydanticAI ``FunctionToolset`` for ``Agent(..., toolsets=[peoplesearch_toolset()])``."""
    return FunctionToolset(peoplesearch_tools(api_key=api_key, client=client, tools=tools))
