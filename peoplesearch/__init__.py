"""Official Python SDK for PeopleSearch.im."""

from .client import OPENAI_TOOLS, PeopleSearchClient, PeopleSearchError

__all__ = ["PeopleSearchClient", "PeopleSearchError", "OPENAI_TOOLS"]
__version__ = "0.1.0"
