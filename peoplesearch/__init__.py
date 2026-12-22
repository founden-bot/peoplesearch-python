"""Official Python SDK for PeopleSearch.im."""

from .client import OPENAI_TOOLS, PeopleSearchClient, PeopleSearchError
from .langchain import PeopleSearchToolkit, get_langchain_tools
from .tools import TOOLS, ToolSpec, openai_tool_schemas, run_tool, run_tool_dict

__all__ = [
    "PeopleSearchClient",
    "PeopleSearchError",
    "OPENAI_TOOLS",
    "PeopleSearchToolkit",
    "get_langchain_tools",
    "TOOLS",
    "ToolSpec",
    "run_tool",
    "run_tool_dict",
    "openai_tool_schemas",
]
__version__ = "0.4.3"
