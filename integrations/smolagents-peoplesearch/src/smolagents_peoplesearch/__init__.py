"""PeopleSearch.im tools for Hugging Face smolagents.

    from smolagents import CodeAgent, InferenceClientModel
    from smolagents_peoplesearch import get_tools

    agent = CodeAgent(tools=get_tools(), model=InferenceClientModel())

One ``smolagents.Tool`` subclass is generated per entry of the core ``peoplesearch.tools.TOOLS``: the name, description
and inputs all come from the core's JSON schemas, so every framework says the same thing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Type

from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS, ToolSpec, run_tool, select_tools
from smolagents import Tool

__version__ = "0.1.0"
INTEGRATION = f"smolagents-peoplesearch/{__version__}"

__all__ = ["PeopleSearchTool", "TOOL_CLASSES", "get_tools", "__version__"]

_TYPES = {"string": "string", "integer": "integer", "number": "number", "boolean": "boolean", "array": "array", "object": "object"}


def _inputs(spec: ToolSpec) -> Dict[str, Dict[str, Any]]:
    """The core JSON-schema properties as smolagents ``inputs`` (optional properties are ``nullable``)."""
    required = set(spec.required)
    out: Dict[str, Dict[str, Any]] = {}
    for key, prop in spec.properties.items():
        entry: Dict[str, Any] = {
            "type": _TYPES.get(prop.get("type", "string"), "any"),
            "description": prop.get("description") or key.replace("_", " "),
        }
        if key not in required:
            entry["nullable"] = True
        out[key] = entry
    return out


class PeopleSearchTool(Tool):
    """Base class of the generated tools: calls the core ``run_tool`` for ``self.name``.

    smolagents checks ``forward`` against ``inputs`` unless ``skip_forward_signature_validation`` is set (the same
    switch its own wrapper tools use); here ``forward`` is generic because the inputs come from the core schema.
    """

    skip_forward_signature_validation = True
    output_type = "string"
    _client: Optional[PeopleSearchClient] = None

    def __init__(self, api_key: Optional[str] = None, client: Optional[PeopleSearchClient] = None) -> None:
        super().__init__()
        self._client = client or PeopleSearchClient(api_key=api_key, integration=INTEGRATION)

    def forward(self, *args: Any, **kwargs: Any) -> str:
        names = list(self.inputs)
        arguments = dict(zip(names, args))
        arguments.update({k: v for k, v in kwargs.items() if v is not None})
        return run_tool(self.name, arguments, self._client)


def _camel(name: str) -> str:
    return "".join(part.capitalize() for part in name.split("_")) + "Tool"


def _build_class(spec: ToolSpec) -> Type[PeopleSearchTool]:
    return type(
        _camel(spec.name),
        (PeopleSearchTool,),
        {
            "name": spec.name,
            "description": spec.description,
            "inputs": _inputs(spec),
            "output_type": "string",
            "__module__": __name__,
            "__doc__": spec.description,
        },
    )


#: One ``Tool`` subclass per core tool, keyed by tool name (for example ``TOOL_CLASSES["search_people"]``).
TOOL_CLASSES: Dict[str, Type[PeopleSearchTool]] = {spec.name: _build_class(spec) for spec in TOOLS}
globals().update({cls.__name__: cls for cls in TOOL_CLASSES.values()})
__all__ += sorted(cls.__name__ for cls in TOOL_CLASSES.values())


def get_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[Sequence[str]] = None,
) -> List[PeopleSearchTool]:
    """Instances of the PeopleSearch.im tools for ``CodeAgent(tools=...)`` / ``ToolCallingAgent(tools=...)``.

    ``api_key`` defaults to the PEOPLESEARCH_API_KEY environment variable; ``tools`` limits which tools are returned.
    """
    ps_client = client or PeopleSearchClient(api_key=api_key, integration=INTEGRATION)
    return [TOOL_CLASSES[spec.name](client=ps_client) for spec in select_tools(list(tools) if tools else None)]
