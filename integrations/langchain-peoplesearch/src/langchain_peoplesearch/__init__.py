"""PeopleSearch.im tools for LangChain and LangGraph agents.

    from langchain_peoplesearch import PeopleSearchToolkit

    tools = PeopleSearchToolkit().get_tools()

The tools are generated from ``peoplesearch.tools.TOOLS``, so names, descriptions and argument schemas are the
ones every PeopleSearch.im framework integration shares.
"""

from .toolkit import PeopleSearchToolkit, get_tools

__version__ = "0.1.0"

__all__ = ["PeopleSearchToolkit", "get_tools", "__version__"]
