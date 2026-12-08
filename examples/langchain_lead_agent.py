"""Ready-to-run LangChain + PeopleSearch.im B2B Lead Research & Verified Email Agent.

Install:
    pip install peoplesearch langchain langchain-openai langchain-core

Set environment variables:
    export PEOPLESEARCH_API_KEY="sk_sift_..."   # https://peoplesearch.im/developers
    export OPENAI_API_KEY="sk-..."

Run:
    python3 langchain-peoplesearch-agent.py
"""

import json
import os
from peoplesearch import PeopleSearchClient, PeopleSearchToolkit


def run_direct_sdk_example() -> None:
    """Fast deterministic run without an LLM (0 LLM tokens, live verified work emails)."""
    client = PeopleSearchClient(api_key=os.environ.get("PEOPLESEARCH_API_KEY"))

    # 1. Free preview search (works even without an API key)
    preview = client.search_people("Heads of Revenue Operations at B2B SaaS companies in London", limit=5)
    print(f"Matched {preview.get('total')} profiles (free preview).")

    # 2. Unlock top 5 profiles with live-verified work emails (misses refunded automatically)
    if client.api_key:
        delivered = client.deliver_people(
            "Heads of Revenue Operations at B2B SaaS companies in London",
            count=5,
            with_email=True,
        )
        print(json.dumps(delivered.get("people", []), indent=2))


def run_langchain_agent_example() -> None:
    """Tool-calling LangChain agent equipped with all 6 PeopleSearch.im tools."""
    from langchain_openai import ChatOpenAI
    from langchain.agents import create_tool_calling_agent, AgentExecutor
    from langchain_core.prompts import ChatPromptTemplate

    toolkit = PeopleSearchToolkit(api_key=os.environ["PEOPLESEARCH_API_KEY"])
    tools = toolkit.get_tools()

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a B2B sales research assistant. Always validate an ICP with "
            "peoplesearch_search_preview first, then unlock only the exact count requested "
            "with peoplesearch_find_people (with_email=True). Return a clean markdown table.",
        ),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    result = executor.invoke({
        "input": "Find 5 VPs of Sales or Heads of Growth at fintech companies in New York with verified work emails."
    })
    print(result["output"])


if __name__ == "__main__":
    if os.environ.get("OPENAI_API_KEY") and os.environ.get("PEOPLESEARCH_API_KEY"):
        run_langchain_agent_example()
    else:
        run_direct_sdk_example()
