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
print(preview["total"], len(preview.get("previews", [])))

# 2. Deliver full profiles + live verified work emails
leads = client.deliver_people(
    "VP Sales at SaaS companies in New York",
    count=10,
    with_email=True,
)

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

# 8. Check credit balance
print(client.credits())
```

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
peoplesearch email --first Jane --last Smith --company stripe.com
peoplesearch verify contact@stripe.com
peoplesearch linkedin https://www.linkedin.com/in/williamhgates
peoplesearch credits
```

## Framework integrations

Each package wraps `peoplesearch.tools` (below), so every framework gets the same 9 tools with the same names, schemas and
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

The same guides for Hugging Face (a Gradio Space), Kaggle and DEV.to are in [`guides/`](guides).

Start with the [quickstart notebook](https://colab.research.google.com/github/founden-bot/peoplesearch-python/blob/main/examples/notebooks/quickstart.ipynb): it runs the free search with no account.
When you need more credits, [buy 100 for $5](https://peoplesearch.im/pricing?pack=starter&utm_source=github&utm_medium=readme&utm_campaign=peoplesearch-python) (one-time, opens Stripe checkout).

`from peoplesearch import PeopleSearchToolkit` (the LangChain toolkit bundled in 0.2/0.3) still works; new code should use `langchain-peoplesearch`.

## AI agent tools for any framework (`peoplesearch.tools`)

`peoplesearch.tools` is the one definition of the agent tools (9 of them: `search_people`, `find_people_with_emails`,
`search_companies`, `find_work_email`, `find_email_from_linkedin`, `lookup_linkedin_profile`, `verify_email`,
`company_intel`, `check_credits`). Every framework package wraps it, so the names, descriptions and schemas an agent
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
- **Pay-as-you-go credit packs:** from $5 (100 credits) to $150 (5,600 credits). Unused credits never expire.
- **Monthly Rollover Plans:** Starter ($19/mo, 600 credits), Growth ($49/mo, 1,800 credits), or Agency ($149/mo, 6,000 credits). Unused credits roll over every month.
- **Pay per call without an API key:** Autonomous agents can also call `/api/pay/*` with USDC via x402 (Base) or MPP (Tempo).

## Migrating from Proxycurl

Proxycurl shut down on July 4, 2025. Replace the four core Proxycurl calls directly:

| Proxycurl endpoint | `peoplesearch` method |
| :--- | :--- |
| Person Profile (`/api/v2/linkedin`) | `client.lookup_linkedin_profile(url)` |
| Company Profile (`/api/linkedin/company`) | `client.lookup_company(url)` |
| Person / Employee Search | `client.deliver_people("Engineers at stripe.com", count=25, with_email=True)` |
| Work Email Lookup | `client.find_linkedin_email(url)` or `client.find_work_email(first, last, domain)` |

See the full [Proxycurl alternatives migration guide](https://peoplesearch.im/blog/best-proxycurl-alternatives-for-developers).

Full docs: [peoplesearch.im/developers](https://peoplesearch.im/developers) | Pricing: [peoplesearch.im/pricing](https://peoplesearch.im/pricing) | MCP Server: [peoplesearch.im/mcp](https://peoplesearch.im/mcp)

## Run on Apify Store (Pay Per Result, No Login)

Prefer running bulk B2B enrichment inside Apify datasets, schedules, or Apify MCP? PeopleSearch.im publishes **30 pay-per-result Actors** on Apify Store (no LinkedIn cookies, no PeopleSearch.im API key required):

- [Apollo URL Scraper](https://apify.com/peoplesearch/apollo-url-scraper?fpr=hz6zsg): Apollo search URL in, B2B leads + optional verified work emails out ($0.002/lead).
- [LinkedIn Sales Navigator Scraper](https://apify.com/peoplesearch/linkedin-sales-navigator-scraper?fpr=hz6zsg): Sales Navigator URL in, leads + verified work emails out ($0.003/lead).
- [Website Contact Details Scraper](https://apify.com/peoplesearch/website-contact-scraper?fpr=hz6zsg): Bulk emails, phones & social links from company websites ($0.003/site).
- [Tech Stack Detector](https://apify.com/peoplesearch/tech-stack-detector?fpr=hz6zsg): 270+ technologies, CMS, CRM & ad pixels ($0.002/site).
- [Company Job Openings](https://apify.com/peoplesearch/company-job-openings?fpr=hz6zsg), [SEC Form D Funding Leads](https://apify.com/peoplesearch/sec-form-d-funding-leads?fpr=hz6zsg), [GitHub Org Engineering Signals](https://apify.com/peoplesearch/github-org-intel?fpr=hz6zsg), and [SSL/CT Subdomain Finder](https://apify.com/peoplesearch/ssl-ct-subdomains?fpr=hz6zsg).

Full 30-Actor catalog & code recipes: [peoplesearch.im/developers/apify](https://peoplesearch.im/developers/apify) · [founden-bot/apify-b2b-lead-enrichment-workflows](https://github.com/founden-bot/apify-b2b-lead-enrichment-workflows).

## Postman API Network & HTTP 402 Pay-Per-Call (x402 / Stripe MPP)

- **Public Postman Workspace (all 29 live endpoints):** [PeopleSearch.im on Postman API Network](https://www.postman.com/peoplesearchim/peoplesearch-im-people-search-email-finder-api/overview)
- **12 HTTP 402 Pay-Per-Call Endpoints (no API key or subscription):** [`/.well-known/x402.json`](https://peoplesearch.im/.well-known/x402.json) covers 6 instant company/domain intelligence endpoints ($0.01 to $0.02/call) plus 6 B2B people and verified email endpoints over Base USDC (x402) and Stripe MPP.
- **Full OpenAPI 3.1 Spec:** [`https://peoplesearch.im/openapi.json`](https://peoplesearch.im/openapi.json)
