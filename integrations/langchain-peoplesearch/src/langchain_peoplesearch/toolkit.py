"""LangChain toolkit generated from the PeopleSearch.im core tool definitions."""

from __future__ import annotations

from typing import Any, Callable, List, Optional

from langchain_core.tools import BaseTool, BaseToolkit, StructuredTool
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

INTEGRATION = "langchain-peoplesearch"


def _version() -> str:
    from . import __version__

    return __version__


def _make_client(api_key: Optional[str] = None, client: Optional[PeopleSearchClient] = None) -> PeopleSearchClient:
    if client is not None:
        return client
    return PeopleSearchClient(api_key=api_key, integration=f"{INTEGRATION}/{_version()}")


def _runner(name: str, client: PeopleSearchClient) -> Callable[..., str]:
    def _call(**kwargs: Any) -> str:
        return run_tool(name, kwargs, client)

    _call.__name__ = name
    return _call


def _to_langchain_tool(spec: ToolSpec, client: PeopleSearchClient) -> StructuredTool:
    # The core's JSON schema is passed straight through as args_schema: LangChain accepts a JSON schema dict.
    return StructuredTool(
        name=spec.name,
        description=spec.description,
        args_schema=spec.parameters,
        func=_runner(spec.name, client),
        metadata={"paid": spec.paid, "provider": "peoplesearch.im"},
    )


def get_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[List[str]] = None,
) -> List[BaseTool]:
    """Return the PeopleSearch.im tools as LangChain ``StructuredTool`` objects.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to use your own
    ``PeopleSearchClient``. ``tools`` is an optional list of tool names to include (default: all of them).
    """
    ps = _make_client(api_key, client)
    return [_to_langchain_tool(spec, ps) for spec in select_tools(tools)]


class PeopleSearchToolkit(BaseToolkit):
    """LangChain toolkit with one tool per PeopleSearch.im capability."""

    api_key: Optional[str] = None
    client: Any = None
    tools: Optional[List[str]] = None

    def get_tools(self) -> List[BaseTool]:
        return get_tools(api_key=self.api_key, client=self.client, tools=self.tools)
