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


## Run in One Click (Google Colab, No Key Required for Free Previews)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/langchain.ipynb)

Run the live LangChain / LangGraph notebook in your browser immediately, or open our worked Q1 2027 playbooks:

- **Q1 Recruiting & Hiring Manager Sprint:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_recruiting_hiring_manager_sprint.ipynb)
- **25-Domain B2B Company-List Enrichment:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_b2b_company_list_enrichment.ipynb)
- **Claude, Gemini & Perplexity MCP Agent:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_claude_gemini_perplexity_mcp_agent.ipynb)

## Q1 2027 Live Accuracy Proof, Monthly Rollover Plans & AWS Marketplace

- **Measured production accuracy (30d external traffic, zero PII):** **85.7%** plain-English search match rate (`n=1,000`; **89.0%** industry+geo+role, **88.0%** company+role, **80.1%** person-name) and **53.4%** live verified work-email hit rate (`n=953`; **61.1%** Recruiting/HR/Talent, **60.0%** C-Suite/Founders, **100%** automatic 1-credit refund on misses; **71,035 refunds** all-time). Full dataset: [DOI 10.5281/zenodo.25889070](https://zenodo.org/records/25889070).
- **Growth Monthly Rollover (Most Popular, 20% off Month 1 through Jan 15, 2027):** **$39.20 Month 1** (then **$49/mo**) for **1,800 credits/month** (~900 verified work emails), unused credits roll over for 12 months, zero seat fees, cancel in 1 click at [peoplesearch.im/pricing?billing=monthly](https://peoplesearch.im/pricing?billing=monthly&utm_source=pypi&utm_medium=package&utm_campaign=langchain-peoplesearch). Also Starter Monthly (**$15.20 mo 1**, then $19/mo, 600 cr) and one-time Trial Pack (**$5 for 150 credits** with +50% first-pack welcome bonus, valid 12 months).
- **Enterprise AWS Marketplace:** Pay **$0.04/credit** metered hourly on your consolidated AWS bill under the AWS Standard Contract at [peoplesearch.im/developers/aws-marketplace](https://peoplesearch.im/developers/aws-marketplace?utm_source=pypi&utm_medium=package&utm_campaign=langchain-peoplesearch).
- **Remote MCP (Claude, Perplexity, Gemini CLI, Cursor):** `https://peoplesearch.im/api/mcp` ([setup guides](https://peoplesearch.im/mcp?utm_source=pypi&utm_medium=package&utm_campaign=langchain-peoplesearch)).
