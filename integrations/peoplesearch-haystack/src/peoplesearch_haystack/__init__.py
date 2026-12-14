"""PeopleSearch.im tools for Haystack agents.

    from peoplesearch_haystack import PeopleSearchToolset

    agent = Agent(chat_generator=..., tools=PeopleSearchToolset())

The tools are plain ``haystack.tools.Tool`` objects generated from ``peoplesearch.tools.TOOLS``.
"""

from .tools import PeopleSearchToolset, get_tools

__version__ = "0.1.0"

__all__ = ["PeopleSearchToolset", "get_tools", "__version__"]
