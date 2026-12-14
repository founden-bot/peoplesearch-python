# pydantic-ai-peoplesearch

PeopleSearch.im tools for PydanticAI agents: free B2B people search, live-verified work emails and company intelligence, as a `FunctionToolset`.

```bash
pip install pydantic-ai-peoplesearch
export PEOPLESEARCH_API_KEY=...
```

Get a free key at https://peoplesearch.im/developers?utm_source=pypi&utm_medium=package&utm_campaign=pydantic-ai-peoplesearch (new accounts get 10 free credits; searching is free).

## Quickstart

```python
from pydantic_ai import Agent
from pydantic_ai_peoplesearch import peoplesearch_toolset

agent = Agent(
    "<your model>",
    instructions="You research B2B prospects. Search first (it is free) and only unlock people the user asks for.",
    toolsets=[peoplesearch_toolset()],
)

result = agent.run_sync("How many heads of growth at Series B fintechs in New York can you find?")
print(result.output)
```

`peoplesearch_toolset(api_key=None, client=None, tools=None)` returns a `FunctionToolset`. The key defaults to `PEOPLESEARCH_API_KEY`; pass `tools=["search_people", "verify_email"]` to expose only some tools. `peoplesearch_tools(...)` returns the same tools as a list of `Tool` objects for `Agent(..., tools=[...])`.

## Tools

The tool names, descriptions and schemas come from the core [peoplesearch](https://pypi.org/project/peoplesearch/) SDK, so every framework integration exposes the same nine tools.

| Tool | What it does | Cost |
|------|--------------|------|
| `search_people` | Plain-English B2B people search: match count and masked previews | Free |
| `search_companies` | Plain-English company search | Free |
| `company_intel` | Live company intelligence for a domain (WHOIS, mail provider, SPF/DMARC, contacts, tech stack, jobs) | 1 credit |
| `check_credits` | The account's credit balance | Free |
| `find_people_with_emails` | Unlock full profiles for a search, with verified work emails | Credits |
| `find_work_email` | Find and verify one person's work email from name and company | Credits |
| `find_email_from_linkedin` | Verified work email for a LinkedIn profile URL | Credits |
| `lookup_linkedin_profile` | Structured data from a LinkedIn profile URL | Credits |
| `verify_email` | Check whether an email address can receive mail | Credits |

## Credits

Searching is free. Unlocking a person costs 1 credit and their verified work email 1 more, refunded on a miss. Credits come in one-time packs from $5 at https://peoplesearch.im/pricing?utm_source=pypi&utm_medium=package&utm_campaign=pydantic-ai-peoplesearch, with no subscription. When credits run out, the tool answer carries a one-click top-up link (`top_up_url`) that the agent can hand to the user.

## Core SDK

This package is a thin adapter over the [peoplesearch](https://pypi.org/project/peoplesearch/) Python SDK, which also has a CLI and a plain client.

MIT licensed.

