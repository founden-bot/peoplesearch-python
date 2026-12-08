"""LangChain / LangGraph tool wrappers for the official PeopleSearch.im Python SDK.

Requires ``langchain-core`` only when ``get_langchain_tools()`` is called:
    pip install "peoplesearch[langchain]"
"""

from __future__ import annotations

import json
from typing import Any, List, Optional

from .client import PeopleSearchClient


def get_langchain_tools(
    client: Optional[PeopleSearchClient] = None,
    *,
    api_key: Optional[str] = None,
) -> List[Any]:
    """Return ready-to-run LangChain ``StructuredTool`` instances backed by PeopleSearch.im.

    Tools included:
    - ``peoplesearch_find_people``: Plain-English B2B people search with verified work emails.
    - ``peoplesearch_search_preview``: Free plain-English search returning masked previews and totals.
    - ``peoplesearch_find_work_email``: Live-verified work email lookup from name + company/domain.
    - ``peoplesearch_verify_email``: Real-time SMTP email verification.
    - ``peoplesearch_company_search``: Plain-English B2B company discovery (free).
    - ``peoplesearch_linkedin_email``: Live-verified work email from a LinkedIn profile URL.
    """
    try:
        from langchain_core.tools import StructuredTool
    except ImportError as exc:
        raise ImportError(
            "langchain-core is required for PeopleSearch LangChain tools. "
            "Install with: pip install 'peoplesearch[langchain]' langchain-core"
        ) from exc

    ps = client or PeopleSearchClient(api_key=api_key)

    def _find_people(query: str, count: int = 5, with_email: bool = True) -> str:
        res = ps.deliver_people(query, count=max(1, min(int(count), 50)), with_email=bool(with_email))
        return json.dumps(res, ensure_ascii=False)

    def _search_preview(query: str, limit: int = 10) -> str:
        res = ps.search_people(query, limit=max(1, min(int(limit), 25)))
        return json.dumps(res, ensure_ascii=False)

    def _find_work_email(firstname: str, lastname: str, company_or_domain: str) -> str:
        res = ps.find_work_email(firstname, lastname, company_or_domain)
        return json.dumps(res, ensure_ascii=False)

    def _verify_email(email: str) -> str:
        res = ps.verify_email(email)
        return json.dumps(res, ensure_ascii=False)

    def _company_search(query: str, limit: int = 10) -> str:
        res = ps.search_companies(query, limit=max(1, min(int(limit), 25)))
        return json.dumps(res, ensure_ascii=False)

    def _linkedin_email(url: str) -> str:
        res = ps.find_linkedin_email(url)
        return json.dumps(res, ensure_ascii=False)

    return [
        StructuredTool.from_function(
            func=_find_people,
            name="peoplesearch_find_people",
            description=(
                "Find real B2B professionals matching a plain-English description "
                "(e.g. 'Series B fintech CTOs in London') with full profiles and live-verified work emails. "
                "1 credit per profile + 1 per verified email (misses refunded automatically)."
            ),
        ),
        StructuredTool.from_function(
            func=_search_preview,
            name="peoplesearch_search_preview",
            description=(
                "Free plain-English B2B people search returning match totals and masked previews "
                "so you can validate an ICP query before spending credits."
            ),
        ),
        StructuredTool.from_function(
            func=_find_work_email,
            name="peoplesearch_find_work_email",
            description=(
                "Find and live-verify a person's work email from firstname, lastname, and company_or_domain. "
                "2 credits when found, 0 credits on a miss."
            ),
        ),
        StructuredTool.from_function(
            func=_verify_email,
            name="peoplesearch_verify_email",
            description="Verify whether a work email address is deliverable in real time (1 credit).",
        ),
        StructuredTool.from_function(
            func=_company_search,
            name="peoplesearch_company_search",
            description="Free plain-English B2B company search returning domains, headcount, industry, and HQ.",
        ),
        StructuredTool.from_function(
            func=_linkedin_email,
            name="peoplesearch_linkedin_email",
            description="Find the live-verified work email for a LinkedIn profile URL (3 credits when found, 0 on miss).",
        ),
    ]


class PeopleSearchToolkit:
    """Convenience LangChain toolkit wrapping ``PeopleSearchClient``."""

    def __init__(
        self,
        client: Optional[PeopleSearchClient] = None,
        *,
        api_key: Optional[str] = None,
    ) -> None:
        self.client = client or PeopleSearchClient(api_key=api_key)

    def get_tools(self) -> List[Any]:
        return get_langchain_tools(self.client)
