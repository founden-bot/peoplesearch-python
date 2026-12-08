"""Official Python SDK for PeopleSearch.im."""

from .client import OPENAI_TOOLS, PeopleSearchClient, PeopleSearchError
from .langchain import PeopleSearchToolkit, get_langchain_tools

__all__ = [
    "PeopleSearchClient",
    "PeopleSearchError",
    "OPENAI_TOOLS",
    "PeopleSearchToolkit",
    "get_langchain_tools",
]
__version__ = "0.2.0"
