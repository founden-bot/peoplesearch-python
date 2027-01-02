# smolagents-peoplesearch

PeopleSearch.im tools for Hugging Face smolagents: free B2B people search, live-verified work emails and company intelligence.

```bash
pip install smolagents-peoplesearch
export PEOPLESEARCH_API_KEY=...
```

Get a free key at https://peoplesearch.im/developers?utm_source=pypi&utm_medium=package&utm_campaign=smolagents-peoplesearch (new accounts get 10 free credits; searching is free).

## Quickstart

```python
from smolagents import CodeAgent, InferenceClientModel
from smolagents_peoplesearch import get_tools

agent = CodeAgent(
    tools=get_tools(),
    model=InferenceClientModel(),  # or any other smolagents model: <your model>
)

agent.run("How many heads of growth at Series B fintechs in New York can you find?")
```

`get_tools(api_key=None, client=None, tools=None)` returns one `Tool` per PeopleSearch.im tool, for `CodeAgent` or `ToolCallingAgent`. The key defaults to `PEOPLESEARCH_API_KEY`; pass `tools=[...]` to expose only some tools. The classes are also available as `smolagents_peoplesearch.TOOL_CLASSES` (for example `TOOL_CLASSES["search_people"]`). Every tool returns its answer as a JSON string.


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

Searching is free. Unlocking a person costs 1 credit and their verified work email 1 more, refunded on a miss. Credits come in one-time packs from $5 at https://peoplesearch.im/pricing?utm_source=pypi&utm_medium=package&utm_campaign=smolagents-peoplesearch, with no subscription. When credits run out, the tool answer carries a one-click top-up link (`top_up_url`) that the agent can hand to the user.

## Core SDK

This package is a thin adapter over the [peoplesearch](https://pypi.org/project/peoplesearch/) Python SDK, which also has a CLI and a plain client.

MIT licensed.



## Run in One Click (Google Colab, No Key Required for Free Previews)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/smolagents.ipynb)

Run the live Hugging Face smolagents notebook in your browser immediately, or open our worked Q1 2027 playbooks:

- **Q1 Recruiting & Hiring Manager Sprint:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_recruiting_hiring_manager_sprint.ipynb)
- **25-Domain B2B Company-List Enrichment:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_b2b_company_list_enrichment.ipynb)
- **Claude, Gemini & Perplexity MCP Agent:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_claude_gemini_perplexity_mcp_agent.ipynb)

## Q1 2027 Live Accuracy Proof, Monthly Rollover Plans & AWS Marketplace

- **Measured production accuracy (30d external traffic, zero PII):** **85.7%** plain-English search match rate (`n=1,000`; **89.0%** industry+geo+role, **88.0%** company+role, **80.1%** person-name) and **53.4%** live verified work-email hit rate (`n=953`; **61.1%** Recruiting/HR/Talent, **60.0%** C-Suite/Founders, **100%** automatic 1-credit refund on misses; **71,035 refunds** all-time). Full dataset: [DOI 10.5281/zenodo.25889070](https://zenodo.org/records/25889070).
- **Growth Monthly Rollover (Most Popular, 20% off Month 1 through Jan 15, 2027):** **$39.20 Month 1** (then **$49/mo**) for **1,800 credits/month** (~900 verified work emails), unused credits roll over for 12 months, zero seat fees, cancel in 1 click at [peoplesearch.im/pricing?billing=monthly](https://peoplesearch.im/pricing?billing=monthly&utm_source=pypi&utm_medium=package&utm_campaign=smolagents-peoplesearch). Also Starter Monthly (**$15.20 mo 1**, then $19/mo, 600 cr) and one-time Trial Pack (**$5 for 150 credits** with +50% first-pack welcome bonus, valid 12 months).
- **Enterprise AWS Marketplace:** Pay **$0.04/credit** metered hourly on your consolidated AWS bill under the AWS Standard Contract at [peoplesearch.im/developers/aws-marketplace](https://peoplesearch.im/developers/aws-marketplace?utm_source=pypi&utm_medium=package&utm_campaign=smolagents-peoplesearch).
- **Remote MCP (Claude, Perplexity, Gemini CLI, Cursor):** `https://peoplesearch.im/api/mcp` ([setup guides](https://peoplesearch.im/mcp?utm_source=pypi&utm_medium=package&utm_campaign=smolagents-peoplesearch)).
