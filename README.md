# peoplesearch

Official zero-dependency Python SDK and CLI for [PeopleSearch.im](https://peoplesearch.im): plain-English B2B people search, LinkedIn profile enrichment, company lookup, and live SMTP-verified work emails.

Built for Python apps, enrichment pipelines, Proxycurl migrations, and AI agents (OpenAI, Anthropic, LangChain, CrewAI, PydanticAI).

## Install

```bash
pip install peoplesearch
```

Zero third-party dependencies (Python 3.9+ standard library only).

## Quick start

Get an API key (`sk_sift_...`) at [peoplesearch.im/developers](https://peoplesearch.im/developers) (new accounts start with 10 free credits; searching is free).

```python
from peoplesearch import PeopleSearchClient

client = PeopleSearchClient()  # reads PEOPLESEARCH_API_KEY from environment

# 1. Free plain-English B2B people search (returns total + masked previews)
preview = client.search_people("Heads of Engineering at Series A startups in London")
print(preview["total"], len(preview.get("results", [])))

# 2. Deliver full profiles + live verified work emails (use new_only=True on scheduled runs)
leads = client.deliver_people(
    "VP Sales at SaaS companies in New York",
    count=10,
    with_email=True,
    new_only=True,
)

# 2b. Account-based batch: find the same role across up to 25 companies in one call
abm = client.people_at_companies(
    ["stripe.com", "linear.app", "vercel.com"],
    who="Head of Engineering",
    per_company=2,
    with_email=True,
)

# 2c. Find the likely hiring manager for a job posting or role + company (free preview)
hm = client.find_hiring_manager(job="Staff Backend Engineer", company="Linear", site="linear.app")

# 3. Find a verified work email by name + company/domain (refunded on miss)
email = client.find_work_email(
    firstname="Jane",
    lastname="Smith",
    company_or_domain="stripe.com",
)

# 4. LinkedIn profile enrichment (Proxycurl replacement)
profile = client.lookup_linkedin_profile("https://www.linkedin.com/in/williamhgates")

# 5. LinkedIn URL -> verified work email
li_email = client.find_linkedin_email("https://www.linkedin.com/in/williamhgates")

# 6. Company firmographics from LinkedIn company URL
company = client.lookup_company("https://www.linkedin.com/company/stripe")

# 7. Real-time email verification
verdict = client.verify_email("contact@stripe.com")

# 8. Check credit balance and usage history
print(client.credits())
print(client.usage(limit=20))
```

Running on a schedule? Pass `new_only=True` to `deliver_people()` to skip everyone your account has unlocked before, and `pay_past_free=True` to `search_people()` if you want to spend 1 credit per search once the daily free search allowance is used up.

## Recipe: a CSV of companies to contacts

[`examples/company_list_to_contacts.py`](examples/company_list_to_contacts.py) needs nothing but Python 3.8+: it reads a CSV of company websites, LinkedIn company pages or names, finds the people you name at each (founder, head of sales, HR manager, in plain words) and writes them back as a CSV with their verified work emails.

```bash
export PEOPLESEARCH_API_KEY=sk_sift_...
python3 examples/company_list_to_contacts.py companies.csv --who "Founder, CEO or owner" --per 2 > contacts.csv
```

A company where nobody holds the role is skipped for free, and the run stops cleanly when credits run out. The same job without code, with a free preview of who is at each company: [peoplesearch.im/tools/company-list](https://peoplesearch.im/tools/company-list). Walkthrough: [peoplesearch.im/developers/python](https://peoplesearch.im/developers/python).

## CLI

```bash
export PEOPLESEARCH_API_KEY="sk_sift_..."

peoplesearch search "CFOs at fintech startups in Berlin"
peoplesearch company-people stripe.com linear.app --who "Head of Engineering" --per 2 --with-email
peoplesearch hiring-manager --job "Staff Backend Engineer" --company "Linear" --site linear.app
peoplesearch email --first Jane --last Smith --company stripe.com
peoplesearch verify contact@stripe.com
peoplesearch linkedin https://www.linkedin.com/in/williamhgates
peoplesearch credits
peoplesearch usage --limit 10
```

## Framework integrations

Each package wraps `peoplesearch.tools` (below), so every framework gets the same 11 tools with the same names, schemas and
top-up link. Each is tested against the framework's current release.

| Framework | Install | Guide |
|---|---|---|
| LangChain / LangGraph | `pip install langchain-peoplesearch` | [README](integrations/langchain-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/langchain.ipynb) |
| CrewAI | `pip install crewai-peoplesearch` | [README](integrations/crewai-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/crewai.ipynb) |
| OpenAI Agents SDK | `pip install openai-agents-peoplesearch` | [README](integrations/openai-agents-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/openai_agents.ipynb) |
| PydanticAI | `pip install pydantic-ai-peoplesearch` | [README](integrations/pydantic-ai-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/pydantic_ai.ipynb) |
| LlamaIndex | `pip install llama-index-tools-peoplesearch` | [README](integrations/llama-index-tools-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/llamaindex.ipynb) |
| Hugging Face smolagents | `pip install smolagents-peoplesearch` | [README](integrations/smolagents-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/smolagents.ipynb) |
| Haystack | `pip install peoplesearch-haystack` | [README](integrations/peoplesearch-haystack) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/haystack.ipynb) |
| Agno | `pip install agno-peoplesearch` | [README](integrations/agno-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/agno.ipynb) |
| Google ADK | `pip install google-adk-peoplesearch` | [README](integrations/google-adk-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/google_adk.ipynb) |
| AutoGen | `pip install autogen-peoplesearch` | [README](integrations/autogen-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/autogen.ipynb) |
| DSPy | `pip install dspy-peoplesearch` | [README](integrations/dspy-peoplesearch) · [Colab](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/dspy.ipynb) |
| MCP (local, stdio) | `uvx peoplesearch-mcp` or `docker run -i --rm -e PEOPLESEARCH_API_KEY ghcr.io/founden-bot/peoplesearch-mcp` | [README](integrations/peoplesearch-mcp) |
| GitHub Actions | `uses: founden-bot/peoplesearch-action@v1` | [README](https://github.com/founden-bot/peoplesearch-action) |

No install at all: MCP hosts that take remote servers (Claude, ChatGPT, Cursor and others) can use the hosted server at
`https://peoplesearch.im/api/mcp`, which signs in with OAuth.

Start with the [quickstart notebook](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/quickstart.ipynb): it runs the free search with no account.
When you need more credits, [buy 100 for $5](https://peoplesearch.im/pricing?pack=starter&utm_source=github&utm_medium=readme&utm_campaign=peoplesearch-python) (one-time, opens Stripe checkout).

`from peoplesearch import PeopleSearchToolkit` (the LangChain toolkit bundled in 0.2/0.3) still works; new code should use `langchain-peoplesearch`.

## AI agent tools for any framework (`peoplesearch.tools`)

`peoplesearch.tools` is the one definition of the agent tools (11 of them: `search_people`, `find_people_with_emails`,
`find_people_at_companies`, `find_hiring_manager`, `search_companies`, `find_work_email`, `find_email_from_linkedin`,
`lookup_linkedin_profile`, `verify_email`, `company_intel`, `check_credits`). Every framework package wraps it, so the names, descriptions and schemas an agent
reads are the same everywhere. `run_tool` returns a JSON string and never raises: when the account runs out of credits
the answer carries a one-click top-up link (`top_up_url`) for the agent to hand the user.

```python
import json
from openai import OpenAI
from peoplesearch.tools import openai_tool_schemas, run_tool

llm = OpenAI()
messages = [{"role": "user", "content": "Find 3 heads of growth at Series B fintechs in New York"}]
reply = llm.chat.completions.create(model="<your model>", messages=messages, tools=openai_tool_schemas())
for call in reply.choices[0].message.tool_calls or []:
    print(run_tool(call.function.name, json.loads(call.function.arguments)))
```

`OPENAI_TOOLS` and `client.run_openai_tool()` from 0.2/0.3 still work.

## Pricing

- **Free starter credits:** 10 free credits on sign-up, plus free people and company search.
- **Pay-as-you-go credit packs:** from $5 (100 credits) to $150 Agency (5,600 credits), $299 Enterprise Bulk (11,000 credits), and $499 Volume Team (19,000 credits, $0.026/cr). Credits are valid for 12 months from purchase, with optional threshold Auto-Top-Up on $19 to $499 packs and $0 seat fees ([Teams & estimator](https://peoplesearch.im/teams?utm_source=github&utm_medium=readme&utm_campaign=python-sdk)).
- **Monthly Rollover Plans:** Starter ($19/mo, 600 credits), Growth ($49/mo, 1,800 credits), or Agency ($149/mo, 6,000 credits). Unused credits roll over for up to 12 months.
- **Pay per call without an API key:** Autonomous agents can also call `/api/pay/*` with USDC via x402 (Base) or MPP (Tempo).

## Migrating from Proxycurl

Proxycurl shut down in July 2025. PeopleSearch.im answers its requests in the same format, so you can keep the `proxycurl-py` package and the code around it. Set two variables:

```bash
BASE_URL=https://peoplesearch.im/api
PROXYCURL_API_KEY=sk_sift_...
```

The [switching guide](https://peoplesearch.im/developers/migrate/proxycurl-alternative) lists the endpoints that work, their prices and the fields that come back empty.

In new code, this package does the same work:

| Proxycurl endpoint | `peoplesearch` method |
| :--- | :--- |
| Person Profile (`/api/v2/linkedin`) | `client.lookup_linkedin_profile(url)` |
| Company Profile (`/api/linkedin/company`) | `client.lookup_company(url)` |
| Person / Employee Search | `client.deliver_people("Engineers at stripe.com", count=25, with_email=True)` |
| Work Email Lookup | `client.find_linkedin_email(url)` or `client.find_work_email(first, last, domain)` |

Full docs: [peoplesearch.im/developers](https://peoplesearch.im/developers) | Pricing: [peoplesearch.im/pricing](https://peoplesearch.im/pricing) | MCP Server: [peoplesearch.im/mcp](https://peoplesearch.im/mcp)

## More Developer Guides & Templates

- **HTTP 402 Pay-Per-Call (x402 & Stripe MPP, zero signup):** https://peoplesearch.im/developers/x402
- **CLI & GitHub Action (`founden-bot/peoplesearch-action@v1`):** https://peoplesearch.im/developers/cli
- **Ready-to-Run Templates (Clay, n8n, LangChain, CrewAI, OpenAI Agents):** https://peoplesearch.im/developers/templates
- **Remote MCP Server (Claude, ChatGPT, Cursor, Windsurf):** https://peoplesearch.im/mcp
- **One-Time Credit Packs (from $5, valid for 12 months):** https://peoplesearch.im/pricing

## AI Assistants, MCP & Live Docs (Claude, Perplexity, Gemini CLI, Cursor, Codex)

- **Remote MCP Server (OAuth 2.1 or API key):** `https://peoplesearch.im/api/mcp` ([setup guides for Claude, Perplexity, Gemini CLI, Cursor, Windsurf, Codex & VS Code](https://peoplesearch.im/developers/cookbooks))
- **Official Claude Plugin:** [PeopleSearch in the Claude Plugin Directory](https://claude.ai/plugins/id/2b4a1146-dc3a-4763-9255-5293552d882d%40anthropic-plugin-directory?via=directory)
- **Official Gemini CLI Extension:** `gemini extensions install https://github.com/founden-bot/peoplesearch-mcp`
- **Reusable Agent Skills (`skills.sh`):** `npx -y skills add founden-bot/peoplesearch-mcp`
- **Live Docs via Context7 MCP:** `/founden-bot/peoplesearch-mcp`, `/founden-bot/peoplesearch-python`, `/founden-bot/peoplesearch-js`
- **Verified n8n Cloud Node:** `n8n-nodes-peoplesearch` ([n8n guide](https://peoplesearch.im/developers/n8n))
- **16 Pay-Per-Call HTTP 402 Endpoints (x402 Base USDC & Tempo MPP):** [peoplesearch.im/developers/x402](https://peoplesearch.im/developers/x402)

## Multi-Assistant MCP & Q1 2027 Prospecting

Use the same PeopleSearch.im API key and shared credit balance ($0 seat fees) across every AI assistant:

- **Claude (Claude.ai, Desktop, Claude Code):** [Claude MCP & Official Plugin Guide](https://peoplesearch.im/mcp/claude)
- **Perplexity (Desktop, Comet, Sonar workflows):** [Perplexity MCP Prospecting Guide](https://peoplesearch.im/mcp/perplexity)
- **Gemini CLI:** Official Gemini CLI Extensions Gallery (`gemini extensions install https://github.com/founden-bot/peoplesearch-mcp`)
- **Pricing:** 10 free credits on signup, Monthly Rollover Plans from $19/mo (unused credits roll over for up to 12 months, cancel anytime), or one-time packs from $5 (valid for 12 months) at [peoplesearch.im/pricing](https://peoplesearch.im/pricing).

## High-Volume Packs ($5 to $499), Auto-Top-Up & Teams

- **One-time prepaid packs (valid for 12 months, $0 seat fees):** Trial **$5** (100 cr; 150 cr with week-1 +50% Welcome bonus), Starter **$19** (500 cr), Scale **$50** (1,800 cr), Agency **$150** (5,600 cr), Enterprise Bulk **$299** (11,000 cr), and Volume Team **$499** (19,000 cr, $0.026/cr).
- **Threshold Auto-Top-Up:** Opt in on any $19 to $499 pack so your balance refills automatically at 50 credits (configurable threshold 5 to 10,000 cr and monthly cap up to $20,000/mo, off anytime).
- **Verified-only CSV deliverability & zero duplicate spend:** Separate mail-server-confirmed (`Verified`) addresses from uncertain rows, refund unfound emails automatically, skip previously unlocked people (`newOnly` / `new_only`), and download instant Stripe PDF team invoices.
- **Built for recruiters, outbound sales teams, researchers, and AI-agent developers:** Estimate shared team credit pools at <https://peoplesearch.im/teams?utm_source=github&utm_medium=readme>, or read the [2027 pay-as-you-go contact lookup guide](https://peoplesearch.im/blog/pay-as-you-go-b2b-contact-lookup-without-annual-contracts-2027?utm_source=github&utm_medium=readme).


## Live Q1 2027 Accuracy Benchmark (Measured Production Traffic)

Measured across **1,000 external production searches** and **953 completed external work-email lookups** (rolling 30-day window ending 2 Jan 2027, internal accounts excluded; full CSV/JSON data and playbooks in [founden-bot/peoplesearch-workflows/accuracy-benchmark-q1-2027](https://github.com/founden-bot/peoplesearch-workflows/tree/main/accuracy-benchmark-q1-2027)):

- **Plain-English search match rate:** **85.7%** overall (**89.0%** industry+geo+role, **88.0%** company+role, **80.1%** person-name)
- **Live verified work-email hit rate:** **53.4%** overall (**61.1%** Recruiting/HR/Talent, **60.0%** C-Suite/Founders, **55.0%** Finance/Ops/Legal)
- **Zero risk on misses:** **100%** automatic 1-credit refund whenever no verified work email is found (**71,035 refunds** issued all-time)
- **Q1 2027 Monthly Rollover Plans (20% off Month 1 through Jan 15):** Starter **$15.20 mo 1** ($19/mo, 600 cr), **Growth $39.20 mo 1** ($49/mo, 1,800 cr/mo, rolls over 12 months), Agency **$119.20 mo 1** ($149/mo, 6,000 cr/mo), or one-time packs from **$5 Trial (150 cr with +50% first-pack welcome bonus)** at [peoplesearch.im/pricing](https://peoplesearch.im/pricing).


## Run Live Worked Examples in One Click (Google Colab, Free Keyless Previews)

| Worked Q1 2027 Playbook | Launch in Colab | Best For |
| :--- | :--- | :--- |
| Q1 Recruiting & Hiring Manager Sprint | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_recruiting_hiring_manager_sprint.ipynb) | Recruiting-ops, talent sourcers (`find_hiring_manager`, `new_only=True`) |
| 25-Domain B2B Company-List Enrichment | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_b2b_company_list_enrichment.ipynb) | B2B researchers, sales-ops (`people_at_companies`, CSV export) |
| Claude, Gemini & Perplexity MCP Agent | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/q1_claude_gemini_perplexity_mcp_agent.ipynb) | Non-ChatGPT AI agent builders (Anthropic Claude, Google ADK, Perplexity, Remote MCP) |

Enterprise teams can also procure metered hourly usage (**$0.04/credit**, AWS Standard Contract) on [AWS Marketplace](https://peoplesearch.im/developers/aws-marketplace).

## Claude, Perplexity, Gemini & TypeScript Ecosystem

- **Claude Code Skill, Gemini CLI Extension & Perplexity Sonar Kit:** https://github.com/founden-bot/peoplesearch-claude-gemini-perplexity-kit
- **Vercel AI SDK (Claude / Gemini / Perplexity):** `npm install peoplesearch-ai-sdk@2.2.0`
- **Mastra AI Agents:** `npm install mastra-peoplesearch@1.0.0`
- **Windmill Workflows:** `npm install windmill-peoplesearch@1.0.0`
- **Proxycurl Drop-in Replacement:** `npm install peoplesearch-proxycurl-shim@1.2.0`
- **Q1 2027 Verified Accuracy Dataset (DOI):** https://doi.org/10.5281/zenodo.25889070
- **AWS Strands Agents + Amazon Bedrock Example:** `examples/aws_strands_bedrock_recruiting_agent.py` (works with AWS Marketplace billing or self-serve API keys)
- **Anthropic Claude Agent SDK + Remote MCP Example:** `examples/claude_agent_sdk_sales_ops.py`
- **Official MCP Registry (`v1.10.2`) & OCI Docker Image:** `im.peoplesearch/email-finder` | `ghcr.io/founden-bot/peoplesearch-mcp:0.1.1` (11 tools)
- **Open Agent Discovery & AI Docs:** [Global A2A Registry](https://www.a2a-registry.org/agent/im.peoplesearch.peoplesearchim) | [Context7 AI Docs](https://context7.com/founden-bot/peoplesearch-claude-gemini-perplexity-kit) | [skills.sh](https://skills.sh/founden-bot/peoplesearch-claude-gemini-perplexity-kit)
