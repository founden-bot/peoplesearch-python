# dspy-peoplesearch

`dspy.Tool` objects that give `dspy.ReAct` agents PeopleSearch.im's B2B people search, verified work emails and company intelligence.

```bash
pip install dspy-peoplesearch
```

```bash
export PEOPLESEARCH_API_KEY=...
```

Get a free key at https://peoplesearch.im/developers?utm_source=pypi&utm_medium=package&utm_campaign=dspy-peoplesearch (new accounts get 10 free credits; searching is free).

## Quickstart

```python
import dspy
from dspy_peoplesearch import get_tools

dspy.configure(lm=dspy.LM(<your model>))

agent = dspy.ReAct("request -> answer", tools=get_tools())
result = agent(request="Find 3 heads of growth at Series B fintechs in New York, with work emails.")
print(result.answer)
```

`get_tools()` returns one `dspy.Tool` per tool. Pass names to offer only some, for example
`get_tools(["search_people", "check_credits"])`.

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
no email is found. Credits come in one-time packs from $5 (https://peoplesearch.im/pricing?utm_source=pypi&utm_medium=package&utm_campaign=dspy-peoplesearch), with no subscription.
When credits run out, the tool's answer carries a one-click top-up link (`top_up_url`) that the agent can hand to you.

## Related

This package is a thin adapter over the core Python SDK, https://pypi.org/project/peoplesearch/, which defines the
tools, their descriptions and schemas for every framework integration.

## License

MIT
