# langchain-peoplesearch

LangChain / LangGraph tools for PeopleSearch.im: B2B people search, verified work emails, LinkedIn lookups and company intelligence.

```bash
pip install langchain-peoplesearch
export PEOPLESEARCH_API_KEY=...
```

Get a free key at https://peoplesearch.im/developers?utm_source=pypi&utm_medium=package&utm_campaign=langchain-peoplesearch (new accounts get 10 free credits; searching is free).

## Quickstart

```python
# pip install langchain   (for create_agent; the tools themselves only need langchain-core)
from langchain.agents import create_agent
from langchain_peoplesearch import PeopleSearchToolkit

tools = PeopleSearchToolkit().get_tools()   # or: from langchain_peoplesearch import get_tools

agent = create_agent("<your model>", tools=tools)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Find 3 heads of growth at Series B fintechs in New York and their work emails."}]}
)
print(result["messages"][-1].content)
```

The tools are plain `langchain_core.tools.StructuredTool` objects, so they also work with LangGraph's `create_react_agent`, `ToolNode` or `model.bind_tools(tools)`. Pick a subset with `get_tools(tools=["search_people", "verify_email"])`.

To use your own client (custom key, base URL or timeout):

```python
from peoplesearch import PeopleSearchClient
from langchain_peoplesearch import get_tools

tools = get_tools(client=PeopleSearchClient(api_key="..."))
```

## Tools

The tool names, descriptions and argument schemas come from the core [`peoplesearch`](https://pypi.org/project/peoplesearch/) package, so every framework integration says the same thing to the model. Every tool returns a JSON string and never raises: a failure comes back as text the agent can read.

| Tool | What it does | Cost |
|---|---|---|
| `search_people` | Plain-English B2B people search: match count, understood criteria, masked previews | Free |
| `search_companies` | Plain-English company search with websites and LinkedIn pages | Free |
| `company_intel` | Live company intelligence for a domain: WHOIS, mail provider, SPF/DMARC, contacts, tech stack, jobs | 1 credit |
| `check_credits` | The account's credit balance | Free |
| `find_people_with_emails` | Unlock people matching a search as full profiles, with verified work emails | Credits |
| `find_work_email` | Find and verify one work email from first name, last name and company | Credits |
| `find_email_from_linkedin` | Find the verified work email behind a LinkedIn profile URL | Credits |
| `lookup_linkedin_profile` | Turn a LinkedIn profile URL into structured JSON | Credits |
| `verify_email` | Check whether an email address can receive mail | Credits |

## Credits

- Searching is free: use `search_people` first to check a search before unlocking anyone.
- Unlocking a person costs 1 credit, and finding their verified work email costs 1 more. The email credit is refunded when no email is found.
- Credits are sold as one-time packs from $5 at https://peoplesearch.im/pricing?utm_source=pypi&utm_medium=package&utm_campaign=langchain-peoplesearch, with no subscription.
- When credits run out, the tool answer carries a one-click top-up link (`top_up_url`), along with an instruction for the agent to hand that link to the user. The credits work on the same API key right away.

## Core SDK

This package is a thin adapter over the PeopleSearch.im Python SDK: https://pypi.org/project/peoplesearch/

## License

MIT
