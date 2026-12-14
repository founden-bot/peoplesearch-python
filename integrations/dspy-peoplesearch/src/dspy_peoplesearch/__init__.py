"""PeopleSearch.im tools for DSPy.

``get_tools()`` returns one ``dspy.Tool`` per core PeopleSearch.im tool, ready for ``dspy.ReAct``. Names, descriptions
and argument schemas come from ``peoplesearch.tools.TOOLS``, and each call goes through ``peoplesearch.tools.run_tool``.

    import dspy
    from dspy_peoplesearch import get_tools

    agent = dspy.ReAct("request -> answer", tools=get_tools())
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import dspy
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

__version__ = "0.1.0"
__all__ = ["get_tools", "__version__"]

INTEGRATION = f"dspy-peoplesearch/{__version__}"

_JSON_TYPES: Dict[str, Any] = {"string": str, "integer": int, "number": float, "boolean": bool}


def _function(spec: ToolSpec, client: PeopleSearchClient) -> Callable[..., str]:
    def call(**kwargs: Any) -> str:
        return run_tool(spec.name, kwargs, client)

    call.__name__ = spec.name
    return call


def _tool(spec: ToolSpec, client: PeopleSearchClient) -> "dspy.Tool":
    args: Dict[str, Any] = {}
    arg_types: Dict[str, Any] = {}
    for name, prop in spec.properties.items():
        schema = dict(prop)
        if name not in spec.required:
            # dspy treats an argument with a "default" key as optional (it is left out of the required list).
            schema["default"] = None
        args[name] = schema
        arg_types[name] = _JSON_TYPES.get(prop.get("type", "string"), Any)
    return dspy.Tool(_function(spec, client), name=spec.name, desc=spec.description, args=args, arg_types=arg_types)


def get_tools(
    names: Optional[List[str]] = None,
    api_key: Optional[str] = None,
    client: Optional[PeopleSearchClient] = None,
    base_url: Optional[str] = None,
) -> List["dspy.Tool"]:
    """The PeopleSearch.im tools for ``dspy.ReAct(..., tools=...)``: all of them, or the ones named.

    ``api_key`` defaults to the ``PEOPLESEARCH_API_KEY`` environment variable. Pass ``client`` to reuse a ready
    ``PeopleSearchClient``.
    """
    if client is None:
        options: Dict[str, Any] = {"api_key": api_key, "integration": INTEGRATION}
        if base_url:
            options["base_url"] = base_url
        client = PeopleSearchClient(**options)
    return [_tool(spec, client) for spec in select_tools(names)]
