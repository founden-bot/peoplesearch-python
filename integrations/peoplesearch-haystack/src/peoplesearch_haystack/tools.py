"""Haystack tools generated from the PeopleSearch.im core tool definitions."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from haystack.core.serialization import generate_qualified_class_name
from haystack.tools import Tool, Toolset
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

INTEGRATION = "peoplesearch-haystack"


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


def _to_haystack_tool(spec: ToolSpec, client: PeopleSearchClient) -> Tool:
    return Tool(
        name=spec.name,
        description=spec.description,
        parameters=spec.parameters,
        function=_runner(spec.name, client),
    )


def get_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[List[str]] = None,
) -> List[Tool]:
    """Return the PeopleSearch.im tools as Haystack ``Tool`` objects.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to use your own
    ``PeopleSearchClient``. ``tools`` is an optional list of tool names to include (default: all of them).
    """
    ps = _make_client(api_key, client)
    return [_to_haystack_tool(spec, ps) for spec in select_tools(tools)]


class PeopleSearchToolset(Toolset):
    """A ``haystack.tools.Toolset`` holding the PeopleSearch.im tools, ready for ``Agent(tools=...)``.

    Serialization stores which tools were selected, never an API key: a restored toolset reads
    ``PEOPLESEARCH_API_KEY`` from the environment.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        client: Optional[PeopleSearchClient] = None,
        tools: Optional[List[str]] = None,
    ) -> None:
        self.selected = list(tools) if tools else None
        super().__init__(tools=get_tools(api_key=api_key, client=client, tools=tools))

    def to_dict(self) -> Dict[str, Any]:
        return {"type": generate_qualified_class_name(type(self)), "data": {"tools": self.selected}}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PeopleSearchToolset":
        return cls(tools=data.get("data", {}).get("tools"))
