# peoplesearch-mcp

<!-- mcp-name: im.peoplesearch/email-finder -->

A local (stdio) MCP server that gives any MCP host PeopleSearch.im's B2B people search, verified work emails and company intelligence.

```bash
uvx peoplesearch-mcp   # or: pipx run peoplesearch-mcp, or: pip install peoplesearch-mcp
```

```bash
export PEOPLESEARCH_API_KEY=...
```

Get a free key at https://peoplesearch.im/developers?utm_source=pypi&utm_medium=package&utm_campaign=peoplesearch-mcp (new accounts get 10 free credits; searching is free).

mcp-name: im.peoplesearch/email-finder

## Quickstart

Add it to your MCP host's server configuration (Claude Desktop, Cursor, Cline, Zed and other hosts that launch
local servers use this same shape):

```json
{
  "mcpServers": {
    "peoplesearch": {
      "command": "uvx",
      "args": ["peoplesearch-mcp"],
      "env": { "PEOPLESEARCH_API_KEY": "..." }
    }
  }
}
```

Then ask the host something like "Find 3 heads of growth at Series B fintechs in New York and their work emails."
The server speaks MCP over stdio. To limit it to some tools or build it into your own program:

```python
from peoplesearch_mcp import build_server

server = build_server(tools=["search_people", "search_companies", "check_credits"])
```

**Hosted server.** If your host supports remote MCP servers you do not need to install anything: the hosted server at
`https://peoplesearch.im/api/mcp` signs you in with OAuth, no API key required. This package is for hosts that run a
local Python server.

## Tools

| Tool | Cost | What it does |
|---|---|---|
| `search_people` | Free | Plain-English B2B people search: match count, criteria it understood, masked previews. |
| `find_people_with_emails` | Credits | Unlock matching people as full profiles with live-verified work emails. |
| `search_companies` | Free | Plain-English B2B company search with websites and LinkedIn pages. |
| `find_work_email` | Credits | Find and verify one person's work email from name and company. |
| `find_email_from_linkedin` | Credits | Verified work email for the person behind a LinkedIn URL. |
| `lookup_linkedin_profile` | Credits | LinkedIn profile URL to structured JSON (role, experience, education, skills). |
| `verify_email` | Credits | Check whether an email address can receive mail. |
| `company_intel` | 1 credit | Live public intelligence for a domain: WHOIS, mail provider, contacts, tech stack, jobs. |
| `check_credits` | Free | The account's credit balance. |

## Credits

Searching is free. Unlocking a person costs 1 credit and finding their verified work email costs 1 more, refunded when
no email is found. Credits come in one-time packs from $5 (https://peoplesearch.im/pricing?utm_source=pypi&utm_medium=package&utm_campaign=peoplesearch-mcp), with no subscription.
When credits run out, the tool's answer carries a one-click top-up link (`top_up_url`) that the agent can hand to you.

## Related

This package is a thin adapter over the core Python SDK, https://pypi.org/project/peoplesearch/, which defines the
tools, their descriptions and schemas for every framework integration.

## License

MIT


## Run in One Click (Google Colab, No Key Required for Free Previews)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_claude_gemini_perplexity_mcp_agent.ipynb)

Run the live Claude, Perplexity, Gemini CLI & Cursor MCP notebook in your browser immediately, or open our worked Q1 2027 playbooks:

- **Q1 Recruiting & Hiring Manager Sprint:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_recruiting_hiring_manager_sprint.ipynb)
- **25-Domain B2B Company-List Enrichment:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_b2b_company_list_enrichment.ipynb)
- **Claude, Gemini & Perplexity MCP Agent:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_claude_gemini_perplexity_mcp_agent.ipynb)

## Q1 2027 Live Accuracy Proof, Monthly Rollover Plans & AWS Marketplace

- **Measured production accuracy (30d external traffic, zero PII):** **85.7%** plain-English search match rate (`n=1,000`; **89.0%** industry+geo+role, **88.0%** company+role, **80.1%** person-name) and **53.4%** live verified work-email hit rate (`n=953`; **61.1%** Recruiting/HR/Talent, **60.0%** C-Suite/Founders, **100%** automatic 1-credit refund on misses; **71,035 refunds** all-time). Full dataset: [DOI 10.5281/zenodo.25889070](https://zenodo.org/records/25889070).
- **Growth Monthly Rollover (Most Popular, 20% off Month 1 through Jan 15, 2027):** **$39.20 Month 1** (then **$49/mo**) for **1,800 credits/month** (~900 verified work emails), unused credits roll over for 12 months, zero seat fees, cancel in 1 click at [peoplesearch.im/pricing?billing=monthly](https://peoplesearch.im/pricing?billing=monthly&utm_source=pypi&utm_medium=package&utm_campaign=peoplesearch-mcp). Also Starter Monthly (**$15.20 mo 1**, then $19/mo, 600 cr) and one-time Trial Pack (**$5 for 150 credits** with +50% first-pack welcome bonus, valid 12 months).
- **Enterprise AWS Marketplace:** Pay **$0.04/credit** metered hourly on your consolidated AWS bill under the AWS Standard Contract at [peoplesearch.im/developers/aws-marketplace](https://peoplesearch.im/developers/aws-marketplace?utm_source=pypi&utm_medium=package&utm_campaign=peoplesearch-mcp).
- **Remote MCP (Claude, Perplexity, Gemini CLI, Cursor):** `https://peoplesearch.im/api/mcp` ([setup guides](https://peoplesearch.im/mcp?utm_source=pypi&utm_medium=package&utm_campaign=peoplesearch-mcp)).
