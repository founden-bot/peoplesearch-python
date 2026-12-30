"""The one definition of PeopleSearch.im's agent tools, shared by every framework integration.

Each integration package (langchain-peoplesearch, llama-index-tools-peoplesearch, crewai-peoplesearch,
pydantic-ai-peoplesearch, openai-agents-peoplesearch, peoplesearch-mcp and the others) is a thin adapter over
``TOOLS`` and ``run_tool``: the names, the descriptions an agent reads, the JSON schemas, what each call costs and what
the agent is told when the account runs out of credits all live here, so every framework says the same thing.

    from peoplesearch.tools import TOOLS, run_tool
    print(run_tool("search_people", {"query": "heads of growth at Series B fintechs in New York"}))

``run_tool`` always returns a JSON string an agent can read. A failure is returned as text, never raised, so an agent
loop keeps going; when the account runs out of credits the text carries the one-click top-up link the API sends.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from .client import PeopleSearchClient, PeopleSearchError

PRICING_URL = "https://peoplesearch.im/pricing"
API_KEYS_URL = "https://peoplesearch.im/developers"


@dataclass(frozen=True)
class ToolSpec:
    """One agent tool: its name, what the agent reads about it, its JSON-schema parameters and the call it makes."""

    name: str
    description: str
    parameters: Dict[str, Any]
    call: Callable[[PeopleSearchClient, Dict[str, Any]], Dict[str, Any]]
    #: True when the call spends credits (searching is free; unlocking people and finding emails are not).
    paid: bool = False

    @property
    def required(self) -> List[str]:
        return list(self.parameters.get("required", []))

    @property
    def properties(self) -> Dict[str, Any]:
        return dict(self.parameters.get("properties", {}))


def _obj(properties: Dict[str, Any], required: List[str]) -> Dict[str, Any]:
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


_QUERY = {
    "type": "string",
    "description": "Who to find, in plain English: role or title, company, location, industry, seniority "
    "(for example: 'VP of Sales at HubSpot' or 'nurse recruiters in Texas').",
}
_URL = {"type": "string", "description": "Full LinkedIn profile URL, like https://www.linkedin.com/in/<handle>."}
_DOMAIN = {"type": "string", "description": "Company website domain, like stripe.com."}

TOOLS: List[ToolSpec] = [
    ToolSpec(
        name="search_people",
        description="Free B2B people search in plain English. Returns how many professionals match, the criteria it "
        "understood and masked previews (name initials, title, company, location). Costs nothing: use it first to "
        "check a search before unlocking anyone. Set pay_past_free=true to spend 1 credit if the daily free search limit is reached.",
        parameters=_obj(
            {
                "query": _QUERY,
                "limit": {"type": "integer", "minimum": 1, "maximum": 25, "description": "Previews to return (default 10)."},
                "pay_past_free": {"type": "boolean", "description": "Spend 1 credit to run this search once the daily free limit is reached."},
            },
            ["query"],
        ),
        call=lambda c, a: c.search_people(
            a["query"],
            limit=a.get("limit") or 10,
            pay_past_free=a.get("pay_past_free"),
        ),
    ),
    ToolSpec(
        name="find_people_with_emails",
        description="Unlock the people matching a plain-English search as full profiles (name, title, company, "
        "LinkedIn URL, location) with their live-verified work emails. Costs 1 credit per person plus 1 per email "
        "found (refunded when none is found). Set new_only=true on recurring runs to skip people already unlocked.",
        parameters=_obj(
            {
                "query": _QUERY,
                "count": {"type": "integer", "minimum": 1, "maximum": 100, "description": "How many people to unlock (default 5)."},
                "with_email": {"type": "boolean", "description": "Also find each person's verified work email (default true)."},
                "new_only": {"type": "boolean", "description": "Skip people this account has unlocked before (default false)."},
            },
            ["query"],
        ),
        call=lambda c, a: c.deliver_people(
            a["query"],
            count=int(a.get("count") or 5),
            with_email=bool(a.get("with_email", True)),
            new_only=a.get("new_only"),
        ),
        paid=True,
    ),
    ToolSpec(
        name="find_people_at_companies",
        description="Find the same role across a list of up to 25 companies in one call (company websites, LinkedIn "
        "company URLs, or company names), with optional live-verified work emails. Companies with no match cost 0 credits.",
        parameters=_obj(
            {
                "companies": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Up to 25 company websites, LinkedIn company URLs, or names (e.g. ['stripe.com', 'linear.app']).",
                },
                "who": {"type": "string", "description": "Plain-English role to find at each company (e.g. 'VP Sales' or 'Head of Engineering')."},
                "per_company": {"type": "integer", "minimum": 1, "maximum": 10, "description": "People to unlock per company (default 2)."},
                "with_email": {"type": "boolean", "description": "Also find each person's verified work email (default true)."},
            },
            ["companies"],
        ),
        call=lambda c, a: c.people_at_companies(
            a["companies"],
            who=a.get("who"),
            per_company=a.get("per_company"),
            with_email=a.get("with_email", True),
        ),
        paid=True,
    ),
    ToolSpec(
        name="find_hiring_manager",
        description="Find the likely hiring manager for a job posting URL or role + company. Free preview returning "
        "matched hiring manager details and a reveal token.",
        parameters=_obj(
            {
                "job": {"type": "string", "description": "Job title or role being hired (e.g. 'Senior Product Designer')."},
                "company": {"type": "string", "description": "Company name (e.g. 'Linear')."},
                "site": {"type": "string", "description": "Company website domain (e.g. 'linear.app')."},
                "place": {"type": "string", "description": "Job location (e.g. 'San Francisco' or 'Remote')."},
                "post": {"type": "string", "description": "Direct URL to the job posting."},
            },
            [],
        ),
        call=lambda c, a: c.find_hiring_manager(
            job=a.get("job"),
            company=a.get("company"),
            site=a.get("site"),
            place=a.get("place"),
            post=a.get("post"),
        ),
    ),
    ToolSpec(
        name="search_companies",
        description="Free B2B company search in plain English (industry, location, size, what they do). Returns "
        "matching companies with their websites and LinkedIn pages.",
        parameters=_obj(
            {"query": {"type": "string", "description": "Companies to find, in plain English (for example: 'logistics software companies in Germany')."},
             "limit": {"type": "integer", "minimum": 1, "maximum": 25, "description": "Companies to return (default 10)."}},
            ["query"],
        ),
        call=lambda c, a: c.search_companies(a["query"], limit=a.get("limit") or 10),
    ),
    ToolSpec(
        name="find_work_email",
        description="Find and live-verify one person's work email from their first name, last name and company name "
        "or website. Costs 2 credits, refunded when no email is found.",
        parameters=_obj(
            {
                "first_name": {"type": "string"},
                "last_name": {"type": "string"},
                "company": {"type": "string", "description": "Company name or website domain, like Stripe or stripe.com."},
            },
            ["first_name", "last_name", "company"],
        ),
        call=lambda c, a: c.find_work_email(a["first_name"], a["last_name"], a["company"]),
        paid=True,
    ),
    ToolSpec(
        name="find_email_from_linkedin",
        description="Find the live-verified work email of the person behind a LinkedIn profile URL. Costs credits, "
        "refunded when no email is found.",
        parameters=_obj({"url": _URL}, ["url"]),
        call=lambda c, a: c.find_linkedin_email(a["url"]),
        paid=True,
    ),
    ToolSpec(
        name="lookup_linkedin_profile",
        description="Turn a LinkedIn profile URL into structured JSON: current role and company, experience, "
        "education, skills and location.",
        parameters=_obj({"url": _URL}, ["url"]),
        call=lambda c, a: c.lookup_linkedin_profile(a["url"]),
        paid=True,
    ),
    ToolSpec(
        name="verify_email",
        description="Check in real time whether an email address can receive mail: deliverable, undeliverable, "
        "risky (catch-all) or unknown.",
        parameters=_obj({"email": {"type": "string", "description": "The email address to check."}}, ["email"]),
        call=lambda c, a: c.verify_email(a["email"]),
        paid=True,
    ),
    ToolSpec(
        name="company_intel",
        description="Live public company intelligence for a domain: WHOIS age and registrar, mail provider, "
        "SPF/DMARC, website contact addresses and social links, tech stack and open jobs. Costs 1 credit, refunded "
        "when the domain cannot be reached.",
        parameters=_obj({"domain": _DOMAIN}, ["domain"]),
        call=lambda c, a: c.company_intel(a["domain"]),
        paid=True,
    ),
    ToolSpec(
        name="check_credits",
        description="The account's credit balance, so the agent can tell the user how many people and emails it "
        "can still unlock.",
        parameters=_obj({}, []),
        call=lambda c, a: c.credits(),
    ),
]

TOOLS_BY_NAME: Dict[str, ToolSpec] = {t.name: t for t in TOOLS}


def select_tools(names: Optional[List[str]] = None) -> List[ToolSpec]:
    """The tools to hand an agent: all of them, or the ones named (unknown names raise ValueError)."""
    if not names:
        return list(TOOLS)
    unknown = [n for n in names if n not in TOOLS_BY_NAME]
    if unknown:
        raise ValueError(f"Unknown PeopleSearch tool(s): {', '.join(unknown)}. Known: {', '.join(TOOLS_BY_NAME)}")
    return [TOOLS_BY_NAME[n] for n in names]


def _failure(exc: PeopleSearchError) -> Dict[str, Any]:
    payload = exc.payload if isinstance(exc.payload, dict) else {}
    out: Dict[str, Any] = {"ok": False, "status": exc.status_code, "error": payload.get("error") or str(exc)}
    message = payload.get("message")
    if message:
        out["message"] = message
    if exc.status_code == 401:
        out["action"] = (
            "This call needs a PeopleSearch.im API key. Create one free at "
            f"{API_KEYS_URL} and set PEOPLESEARCH_API_KEY (every new account starts with free credits)."
        )
    elif exc.status_code == 402:
        top_up = payload.get("topUp") if isinstance(payload.get("topUp"), dict) else {}
        link = top_up.get("buyUrl") or top_up.get("pricing") or PRICING_URL
        out["action"] = (
            "The PeopleSearch.im account is out of credits. Tell the user, and give them this link to add credits "
            f"(one-time packs from $5, no subscription; the credits work on this same API key right away): {link}"
        )
        if top_up.get("message"):
            out["top_up"] = top_up["message"]
        out["top_up_url"] = link
    elif exc.status_code in (429, 503):
        out["action"] = "Temporarily unavailable on PeopleSearch.im's side; nothing was charged. Try again in a minute."
    return out


def run_tool_dict(name: str, arguments: Optional[Dict[str, Any]] = None, client: Optional[PeopleSearchClient] = None) -> Dict[str, Any]:
    """Run one tool and return its answer as a dict. Errors come back as ``{"ok": False, ...}``, never raised."""
    spec = TOOLS_BY_NAME.get(name)
    if spec is None:
        return {"ok": False, "error": f"Unknown tool {name!r}. Known: {', '.join(TOOLS_BY_NAME)}"}
    args = {k: v for k, v in (arguments or {}).items() if v is not None}
    missing = [k for k in spec.required if k not in args or args[k] in ("", None)]
    if missing:
        return {"ok": False, "error": f"Missing required argument(s): {', '.join(missing)}"}
    try:
        return spec.call(client or PeopleSearchClient(), args)
    except PeopleSearchError as exc:
        return _failure(exc)


def run_tool(name: str, arguments: Optional[Dict[str, Any]] = None, client: Optional[PeopleSearchClient] = None) -> str:
    """Run one tool and return its answer as a JSON string an agent reads (errors included, never raised)."""
    return json.dumps(run_tool_dict(name, arguments, client), ensure_ascii=False, default=str)


def openai_tool_schemas(names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """The tools in OpenAI's function-calling format (Chat Completions ``tools=``)."""
    return [
        {"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.parameters}}
        for t in select_tools(names)
    ]
