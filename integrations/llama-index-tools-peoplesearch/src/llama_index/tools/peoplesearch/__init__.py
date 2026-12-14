"""PeopleSearch.im tool spec for LlamaIndex agents.

    from llama_index.tools.peoplesearch import PeopleSearchToolSpec

    tools = PeopleSearchToolSpec().to_tool_list()
"""

from llama_index.tools.peoplesearch.base import PeopleSearchToolSpec

__version__ = "0.1.0"

__all__ = ["PeopleSearchToolSpec", "__version__"]
