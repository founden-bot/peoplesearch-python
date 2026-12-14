---
title: Give your Python AI agent B2B people search and verified work emails
published: false
description: One pip install adds plain-English people search and verified work emails to LangChain, CrewAI, PydanticAI, LlamaIndex, OpenAI Agents, smolagents and more. The search is free.
tags: python, ai, langchain, tutorial
canonical_url: https://github.com/founden-bot/peoplesearch-python
---

Sales and recruiting agents keep hitting the same wall: the model can write the email, but it cannot find the person.
This walkthrough gives a Python agent a real B2B people search, in plain English, plus verified work emails, in a few
lines. The search part is free and runs without an account, so you can try everything below right now.

Every snippet here is executed weekly in CI from the
[notebooks in the repo](https://github.com/founden-bot/peoplesearch-python/tree/main/examples/notebooks).

## 1. Search in plain English (free, no key)

```bash
pip install peoplesearch
```

```python
from peoplesearch import run_tool_dict

result = run_tool_dict("search_people", {"query": "Heads of growth at fintech companies in New York"})
print(result["total"], "matches | understood as:", result["summary"])
for person in result["results"]:
    print(person["maskedName"], "|", person["title"], "|", person["location"])
```

You get the number of people who match, how the request was understood (role, industry, location), and the first
matches. Without a key that is 3 results a search and 10 searches a day; a free account's key returns 25 a page with paging.

Companies work the same way:

```python
run_tool_dict("search_companies", {"query": "Series B fintech companies in New York"})
```

## 2. Get the people and their verified work emails

Unlocking a full profile costs 1 credit and its verified work email 1 more, refunded when no email is found. A free
account comes with free credits: [get your API key](https://peoplesearch.im/developers?utm_source=devto&utm_medium=article&utm_campaign=python-agents).

```bash
export PEOPLESEARCH_API_KEY=...
```

```python
people = run_tool_dict("find_people_with_emails", {
    "query": "Heads of growth at fintech companies in New York",
    "count": 5,
    "with_email": True,
})
```

## 3. Hand the same tools to your agent framework

Each framework package exposes the same tools with the same JSON schemas, so you can switch frameworks without
rewriting prompts.

**LangChain / LangGraph**

```python
# pip install langchain-peoplesearch langchain langchain-openai
from langchain.agents import create_agent
from langchain_peoplesearch import get_tools

agent = create_agent("openai:gpt-5.6-luna", tools=get_tools(),
    system_prompt="You research B2B prospects. Search first (it is free) and only unlock people the user asks for.")
out = agent.invoke({"messages": [{"role": "user", "content": "How many heads of growth at fintechs in New York can you find?"}]})
print(out["messages"][-1].content)
```

**CrewAI**

```python
# pip install crewai-peoplesearch
from crewai import Agent, Crew, Task
from crewai_peoplesearch import get_tools

researcher = Agent(role="Sales researcher", goal="Find the right people and their verified work emails",
                   backstory="You search first, which is free, and never guess an email address.", tools=get_tools())
task = Task(description="Find 3 heads of growth at fintechs in New York.", expected_output="Title, company, location.", agent=researcher)
print(Crew(agents=[researcher], tasks=[task]).kickoff())
```

**PydanticAI**

```python
# pip install pydantic-ai-peoplesearch "pydantic-ai-slim[openai]"
from pydantic_ai import Agent
from pydantic_ai_peoplesearch import peoplesearch_toolset

agent = Agent("openai:gpt-5.6-luna", toolsets=[peoplesearch_toolset()])
print(agent.run_sync("How many CTOs of Series A startups in Berlin can you find?").output)
```

The rest, each with a runnable Colab notebook:

| Framework | Install |
|---|---|
| LlamaIndex | `pip install llama-index-tools-peoplesearch` |
| OpenAI Agents SDK | `pip install openai-agents-peoplesearch` |
| Hugging Face smolagents | `pip install smolagents-peoplesearch` |
| Haystack | `pip install peoplesearch-haystack` |
| Agno | `pip install agno-peoplesearch` |
| Google ADK | `pip install google-adk-peoplesearch` |
| AutoGen | `pip install autogen-peoplesearch` |
| DSPy | `pip install dspy-peoplesearch` |

## 4. Or skip the install: MCP

Claude, ChatGPT, Cursor and other MCP hosts can use the hosted server at `https://peoplesearch.im/api/mcp` (OAuth sign-in).
For local stdio, `uvx peoplesearch-mcp` or `docker run -i --rm -e PEOPLESEARCH_API_KEY ghcr.io/founden-bot/peoplesearch-mcp`.

## 5. When the credits run out

Tools return JSON and never raise. When an account is out of credits, the result says so and carries a `top_up_url`:
a one-click Stripe checkout for that same API key, which your agent can hand to the user. The credits work on the same
key as soon as the payment clears.

Packs are one-time, no subscription: $5 for 100 credits, $19 for 500, $50 for 1,800.
[Buy the $5 pack](https://peoplesearch.im/pricing?pack=starter&utm_source=devto&utm_medium=article&utm_campaign=python-agents) (opens Stripe checkout).

## Links

- Python SDK and all framework packages: [github.com/founden-bot/peoplesearch-python](https://github.com/founden-bot/peoplesearch-python)
- API reference: [peoplesearch.im/developers](https://peoplesearch.im/developers?utm_source=devto&utm_medium=article&utm_campaign=python-agents)
- GitHub Action for CI enrichment: [founden-bot/peoplesearch-action](https://github.com/founden-bot/peoplesearch-action)
