"""Anthropic Claude Agent SDK + PeopleSearch.im Remote MCP B2B sales-ops & recruiting workflow.

Connects Claude Code / Anthropic Claude Agent SDK directly to PeopleSearch.im's Streamable HTTP
Remote MCP server (https://peoplesearch.im/api/mcp) for live B2B people search, hiring manager
lookup, 25-domain batch enrichment, and SMTP-verified work emails (0 credits charged on misses).

Setup:
    pip install claude-agent-sdk
    export ANTHROPIC_API_KEY="sk-ant-..."
    export PEOPLESEARCH_API_KEY="sk_sift_..."   # free starter credits at https://peoplesearch.im/developers

Run:
    python examples/claude_agent_sdk_sales_ops.py
"""

from __future__ import annotations

import asyncio
import os

try:
    from claude_agent_sdk import ClaudeAgentOptions, query
except ImportError as exc:  # pragma: no cover - optional runtime dependency
    raise SystemExit(
        "Install Anthropic Claude Agent SDK first: pip install claude-agent-sdk"
    ) from exc


def build_options(api_key: str) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        mcp_servers={
            "peoplesearch": {
                "type": "http",
                "url": "https://peoplesearch.im/api/mcp",
                "headers": {
                    "Authorization": f"Bearer {api_key}",
                },
            }
        },
        allowed_tools=[
            "mcp__peoplesearch__find_people",
            "mcp__peoplesearch__unlock_person",
            "mcp__peoplesearch__find_work_email",
            "mcp__peoplesearch__find_hiring_manager",
            "mcp__peoplesearch__company_domain_intel",
        ],
        system_prompt=(
            "You are a Q1 B2B recruiting and sales-ops assistant using PeopleSearch.im MCP. "
            "Always confirm target roles and company domains, return only verified work emails, "
            "and summarize credit usage clearly."
        ),
    )


async def main() -> None:
    api_key = os.environ.get("PEOPLESEARCH_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Set PEOPLESEARCH_API_KEY from https://peoplesearch.im/developers "
            "(pay-as-you-go packs from $5 or monthly rollover at https://peoplesearch.im/pricing)."
        )
    prompt = os.environ.get(
        "PROMPT",
        "Find the likely hiring manager for Senior Backend Engineer at stripe.com and verify their work email.",
    )
    options = build_options(api_key)
    async for message in query(prompt=prompt, options=options):
        print(message)


if __name__ == "__main__":
    asyncio.run(main())
