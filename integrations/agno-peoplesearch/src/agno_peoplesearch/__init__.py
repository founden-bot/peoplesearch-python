"""PeopleSearch.im tools for Agno agents.

``PeopleSearchTools`` is an Agno ``Toolkit``. Every function in it is generated from the core
``peoplesearch.tools.TOOLS`` list, so names, descriptions and JSON schemas are the same as in every other PeopleSearch.im
integration, and each call goes through ``peoplesearch.tools.run_tool``.

    from agno.agent import Agent
    from agno_peoplesearch import PeopleSearchTools

    agent = Agent(model=<your model>, tools=[PeopleSearchTools()])
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from agno.tools import Toolkit
from agno.tools.function import Function
from peoplesearch import PeopleSearchClient
from peoplesearch.tools import ToolSpec, run_tool, select_tools

__version__ = "0.1.0"
__all__ = ["PeopleSearchTools", "__version__"]

INTEGRATION = f"agno-peoplesearch/{__version__}"


def _entrypoint(spec: ToolSpec, client: PeopleSearchClient) -> Callable[..., str]:
    def call(**kwargs: Any) -> str:
        return run_tool(spec.name, kwargs, client)

    call.__name__ = spec.name
    call.__doc__ = spec.description
    return call


class PeopleSearchTools(Toolkit):
    """B2B people search, verified work emails and company intelligence from PeopleSearch.im.

    Args:
        api_key: PeopleSearch.im API key. Defaults to the ``PEOPLESEARCH_API_KEY`` environment variable.
        base_url: Override the API host (for testing).
        client: A ready ``PeopleSearchClient`` (takes precedence over ``api_key`` and ``base_url``).
        **kwargs: Passed to Agno's ``Toolkit`` (for example ``include_tools=["search_people"]`` or
            ``requires_confirmation_tools=["find_people_with_emails"]``).
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        client: Optional[PeopleSearchClient] = None,
        **kwargs: Any,
    ) -> None:
        if client is None:
            options: Dict[str, Any] = {"api_key": api_key, "integration": INTEGRATION}
            if base_url:
                options["base_url"] = base_url
            client = PeopleSearchClient(**options)
        self.client = client
        functions: List[Function] = [
            Function(
                name=spec.name,
                description=spec.description,
                parameters=spec.parameters,
                entrypoint=_entrypoint(spec, client),
                skip_entrypoint_processing=True,
            )
            for spec in select_tools()
        ]
        kwargs.setdefault("name", "peoplesearch")
        super().__init__(tools=functions, **kwargs)
