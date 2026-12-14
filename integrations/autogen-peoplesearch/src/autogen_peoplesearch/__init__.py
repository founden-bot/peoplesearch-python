"""PeopleSearch.im tools for AutoGen (AgentChat 0.4+ and ``autogen-core``).

``get_tools()`` returns one ``autogen_core.tools.BaseTool`` per core PeopleSearch.im tool, ready for
``AssistantAgent(tools=...)``. Names, descriptions and JSON schemas come from ``peoplesearch.tools.TOOLS``, and each
call goes through ``peoplesearch.tools.run_tool``.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional, Tuple, Type

from autogen_core import CancellationToken
from autogen_core.tools import BaseTool, ToolSchema
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools
from pydantic import BaseModel, Field, create_model

__version__ = "0.1.0"
__all__ = ["PeopleSearchTool", "get_tools", "__version__"]

INTEGRATION = f"autogen-peoplesearch/{__version__}"

_JSON_TYPES: Dict[str, Any] = {"string": str, "integer": int, "number": float, "boolean": bool}


def _args_model(spec: ToolSpec) -> Type[BaseModel]:
    """A pydantic model with the fields of the tool's core JSON schema (the schema itself is served unchanged)."""
    fields: Dict[str, Tuple[Any, Any]] = {}
    for name, prop in spec.properties.items():
        py_type = _JSON_TYPES.get(prop.get("type", "string"), Any)
        description = prop.get("description")
        if name in spec.required:
            fields[name] = (py_type, Field(..., description=description))
        else:
            fields[name] = (Optional[py_type], Field(None, description=description))
    return create_model(f"{spec.name}_args", **fields)  # type: ignore[call-overload]


class PeopleSearchTool(BaseTool[BaseModel, BaseModel]):
    """One PeopleSearch.im tool as an AutoGen tool. Build them with :func:`get_tools`."""

    def __init__(self, spec: ToolSpec, client: PeopleSearchClient) -> None:
        super().__init__(_args_model(spec), str, spec.name, spec.description)
        self._spec = spec
        self._client = client

    @property
    def schema(self) -> ToolSchema:
        # Serve the core schema as written instead of the one pydantic derives from the args model.
        return ToolSchema(name=self._spec.name, description=self._spec.description, parameters=self._spec.parameters)  # type: ignore[typeddict-item]

    async def run(self, args: BaseModel, cancellation_token: CancellationToken) -> str:  # type: ignore[override]
        arguments = args.model_dump(exclude_none=True)
        # The core client is blocking (urllib), so keep it off the event loop.
        return await asyncio.get_running_loop().run_in_executor(None, lambda: run_tool(self._spec.name, arguments, self._client))


def get_tools(
    names: Optional[List[str]] = None,
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    base_url: Optional[str] = None,
) -> List[PeopleSearchTool]:
    """The PeopleSearch.im tools for ``AssistantAgent(tools=...)``: all of them, or the ones named.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to reuse a ready
    ``PeopleSearchClient``.
    """
    if client is None:
        options: Dict[str, Any] = {"api_key": api_key, "integration": INTEGRATION}
        if base_url:
            options["base_url"] = base_url
        client = PeopleSearchClient(**options)
    return [PeopleSearchTool(spec, client) for spec in select_tools(names)]
