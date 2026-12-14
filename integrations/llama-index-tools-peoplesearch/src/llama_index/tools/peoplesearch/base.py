"""LlamaIndex tool spec generated from the PeopleSearch.im core tool definitions."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Type

from llama_index.core.bridge.pydantic import BaseModel, Field, create_model
from llama_index.core.tools.tool_spec.base import SPEC_FUNCTION_TYPE, BaseToolSpec
from llama_index.core.tools.types import ToolMetadata
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

INTEGRATION = "llama-index-tools-peoplesearch"

_PY_TYPES: Dict[str, Any] = {"string": str, "integer": int, "number": float, "boolean": bool}


def _schema_model(spec: ToolSpec) -> Type[BaseModel]:
    """A pydantic model with the same fields as the core JSON schema (LlamaIndex wants a model as fn_schema)."""
    required = set(spec.required)
    fields: Dict[str, Any] = {}
    for key, prop in spec.properties.items():
        py_type = _PY_TYPES.get(prop.get("type", "string"), str)
        constraints: Dict[str, Any] = {}
        if "minimum" in prop:
            constraints["ge"] = prop["minimum"]
        if "maximum" in prop:
            constraints["le"] = prop["maximum"]
        description = prop.get("description")
        if key in required:
            fields[key] = (py_type, Field(..., description=description, **constraints))
        else:
            fields[key] = (Optional[py_type], Field(None, description=description, **constraints))
    return create_model(spec.name, **fields)


def _runner(name: str, client: PeopleSearchClient) -> Callable[..., str]:
    def _call(**kwargs: Any) -> str:
        return run_tool(name, kwargs, client)

    _call.__name__ = name
    return _call


class PeopleSearchToolSpec(BaseToolSpec):
    """PeopleSearch.im tools: B2B people search, verified work emails, LinkedIn lookups and company intelligence.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to use your own
    ``PeopleSearchClient``, and ``tools`` (a list of tool names) to expose only some of the tools.
    """

    spec_functions: List[SPEC_FUNCTION_TYPE]

    def __init__(
        self,
        api_key: Optional[str] = None,
        client: Optional[PeopleSearchClient] = None,
        tools: Optional[List[str]] = None,
    ) -> None:
        from llama_index.tools.peoplesearch import __version__

        self.client = client or PeopleSearchClient(api_key=api_key, integration=f"{INTEGRATION}/{__version__}")
        self._specs = {spec.name: spec for spec in select_tools(tools)}
        self.spec_functions = list(self._specs)
        for name in self._specs:
            setattr(self, name, _runner(name, self.client))

    def get_metadata_from_fn_name(
        self, fn_name: str, spec_functions: Optional[List[SPEC_FUNCTION_TYPE]] = None
    ) -> Optional[ToolMetadata]:
        spec = self._specs.get(fn_name)
        if spec is None:
            return None
        return ToolMetadata(name=spec.name, description=spec.description, fn_schema=_schema_model(spec))
