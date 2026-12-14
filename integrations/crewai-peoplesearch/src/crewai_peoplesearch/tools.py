"""CrewAI tools generated from the PeopleSearch.im core tool definitions."""

from typing import Any, Dict, List, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field, create_model
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import TOOLS, ToolSpec, run_tool, select_tools

INTEGRATION = "crewai-peoplesearch"

_PY_TYPES: Dict[str, Any] = {"string": str, "integer": int, "number": float, "boolean": bool}


def _version() -> str:
    from . import __version__

    return __version__


def _args_model(spec: ToolSpec) -> Type[BaseModel]:
    """A pydantic args_schema with the same fields, bounds and descriptions as the core JSON schema."""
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
    return create_model(f"{_class_name(spec.name)}Input", __module__=__name__, **fields)


def _class_name(tool_name: str) -> str:
    return "".join(part.capitalize() for part in tool_name.split("_")) + "Tool"


class PeopleSearchBaseTool(BaseTool):
    """Shared behavior: every PeopleSearch.im tool runs the core ``run_tool`` and returns its JSON string."""

    client: Any = Field(default=None, exclude=True, repr=False)

    def _run(self, **kwargs: Any) -> str:
        if self.client is None:
            self.client = PeopleSearchClient(integration=f"{INTEGRATION}/{_version()}")
        return run_tool(self.name, kwargs, self.client)


def _build_class(spec: ToolSpec) -> Type[PeopleSearchBaseTool]:
    return create_model(  # type: ignore[call-overload,no-any-return]
        _class_name(spec.name),
        __base__=PeopleSearchBaseTool,
        __module__=__name__,
        name=(str, spec.name),
        description=(str, spec.description),
        args_schema=(Type[BaseModel], _args_model(spec)),
    )


#: tool name -> the BaseTool subclass for it
TOOL_CLASSES: Dict[str, Type[PeopleSearchBaseTool]] = {spec.name: _build_class(spec) for spec in TOOLS}

# create_model builds the class in this module's namespace, but name it at module level so it can be found by
# qualified name (CrewAI looks tools up by module path when restoring them).
globals().update({cls.__name__: cls for cls in TOOL_CLASSES.values()})


def get_tools(
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    tools: Optional[List[str]] = None,
) -> List[BaseTool]:
    """Return the PeopleSearch.im tools as CrewAI ``BaseTool`` instances.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to use your own
    ``PeopleSearchClient``. ``tools`` is an optional list of tool names to include (default: all of them).
    """
    ps = client or PeopleSearchClient(api_key=api_key, integration=f"{INTEGRATION}/{_version()}")
    return [TOOL_CLASSES[spec.name](client=ps) for spec in select_tools(tools)]
