"""AWS Strands Agents SDK + Amazon Bedrock + PeopleSearch.im recruiting & sales-ops agent.

Connects Amazon Bedrock models (Claude / Nova via AWS Strands Agents) to PeopleSearch.im
for plain-English B2B people search, hiring manager lookup, 25-domain batch team lookup,
and live SMTP-verified work emails (0 credits charged on email misses).

Procurement options:
- AWS Marketplace usage-based billing: https://peoplesearch.im/developers/aws-marketplace
- Self-serve pay-as-you-go credit packs ($5+) or monthly rollover: https://peoplesearch.im/pricing

Install:
    pip install peoplesearch strands-agents

Run:
    export PEOPLESEARCH_API_KEY="sk_sift_..."
    python examples/aws_strands_bedrock_recruiting_agent.py
"""

from __future__ import annotations

import json
import os
from typing import Any

from peoplesearch import PeopleSearch

try:
    from strands import Agent, tool
except ImportError as exc:  # pragma: no cover - optional runtime dependency
    raise SystemExit(
        "Install AWS Strands Agents first: pip install strands-agents peoplesearch"
    ) from exc


def _client() -> PeopleSearch:
    api_key = os.environ.get("PEOPLESEARCH_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Set PEOPLESEARCH_API_KEY from https://peoplesearch.im/developers "
            "(or subscribe via AWS Marketplace at https://peoplesearch.im/developers/aws-marketplace)."
        )
    return PeopleSearch(api_key=api_key)


@tool
def search_b2b_people(query: str, limit: int = 10) -> str:
    """Search global B2B professionals in plain English (e.g. 'VP Engineering at fintech companies in New York')."""
    res = _client().search(query=query, limit=min(max(limit, 1), 25))
    return json.dumps(res, default=str)


@tool
def find_verified_work_email(name: str, company: str) -> str:
    """Find and live SMTP-verify a professional's work email by full name and company or domain (miss = 0 credits)."""
    res = _client().email_find(name=name, company=company)
    return json.dumps(res, default=str)


@tool
def find_company_decision_makers(domains: list[str], role: str, per_company: int = 2) -> str:
    """Find matching decision makers across up to 25 company domains in a single batch call."""
    client = _client()
    payload: dict[str, Any] = {
        "domains": domains[:25],
        "role": role,
        "limit_per_company": min(max(per_company, 1), 10),
    }
    res = client.request("POST", "/api/v1/companies/people", json=payload)
    return json.dumps(res, default=str)


def build_agent() -> Agent:
    return Agent(
        system_prompt=(
            "You are a Q1 B2B recruiting and sales-ops research assistant backed by PeopleSearch.im. "
            "Use search_b2b_people for plain-English discovery, find_company_decision_makers for multi-domain "
            "account lists (up to 25 domains per call), and find_verified_work_email to retrieve SMTP-verified work emails."
        ),
        tools=[search_b2b_people, find_verified_work_email, find_company_decision_makers],
    )


if __name__ == "__main__":
    agent = build_agent()
    prompt = os.environ.get(
        "PROMPT",
        "Find 3 VP of Engineering or Head of Platform leaders at linear.app and vercel.com with verified work emails.",
    )
    print(agent(prompt))
