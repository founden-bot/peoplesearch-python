"""Zero-dependency HTTP client for the PeopleSearch.im REST API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://peoplesearch.im"
DEFAULT_TIMEOUT = 30.0
USER_AGENT = "peoplesearch-python/0.5.1"


class PeopleSearchError(Exception):
    """Raised when the PeopleSearch.im API returns an HTTP error or invalid JSON."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        payload: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


OPENAI_TOOLS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "search_people",
            "description": "Free plain-English B2B people search. Returns total match count, interpreted criteria, and masked previews.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Plain-English description of the people to find (role, company, location, industry).",
                    },
                    "limit": {"type": "integer", "minimum": 1, "maximum": 25},
                    "pay_past_free": {
                        "type": "boolean",
                        "description": "Spend 1 credit to run a search once the free daily search limit is reached.",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deliver_people",
            "description": "Unlock full B2B profiles matching a plain-English query, optionally with live verified work emails.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Plain-English search query."},
                    "count": {"type": "integer", "minimum": 1, "maximum": 100, "default": 5},
                    "with_email": {"type": "boolean", "default": True},
                    "new_only": {
                        "type": "boolean",
                        "description": "Skip people this account has unlocked before so recurring runs return new contacts.",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_people_at_companies",
            "description": "Find the same role at a list of up to 25 companies in one call, with optional live-verified work emails.",
            "parameters": {
                "type": "object",
                "properties": {
                    "companies": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Up to 25 company websites, LinkedIn company URLs, or company names.",
                    },
                    "who": {"type": "string", "description": "Plain-English role to find at each company (e.g. 'VP Sales')."},
                    "per_company": {"type": "integer", "minimum": 1, "maximum": 10, "default": 2},
                    "with_email": {"type": "boolean", "default": True},
                },
                "required": ["companies"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_work_email",
            "description": "Find and live-verify a person's work email from their first name, last name, and company or domain.",
            "parameters": {
                "type": "object",
                "properties": {
                    "firstname": {"type": "string"},
                    "lastname": {"type": "string"},
                    "company_or_domain": {"type": "string"},
                },
                "required": ["firstname", "lastname", "company_or_domain"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_linkedin_profile",
            "description": "Enrich a LinkedIn profile URL into structured role, company, experience, education, and skills JSON.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full LinkedIn profile URL (https://www.linkedin.com/in/...)."}
                },
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "verify_email",
            "description": "Check in real time whether an email address is deliverable, undeliverable, risky, or unknown.",
            "parameters": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            },
        },
    },
]


class PeopleSearchClient:
    """Client for PeopleSearch.im /api/v1/* endpoints.

    Reads ``PEOPLESEARCH_API_KEY`` from the environment when ``api_key`` is omitted.
    Free searches work even without an API key (rate-limited).
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        integration: Optional[str] = None,
    ) -> None:
        self.api_key = (api_key if api_key is not None else os.environ.get("PEOPLESEARCH_API_KEY", "")).strip() or None
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        # The framework package making the calls (for example "langchain-peoplesearch/0.1.0"), added to the User-Agent.
        self.user_agent = f"{USER_AGENT} {integration}" if integration else USER_AGENT

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                url = f"{url}?{urllib.parse.urlencode(clean)}"

        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        data: Optional[bytes] = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")

        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            payload: Optional[Dict[str, Any]] = None
            msg = f"HTTP {exc.code} calling {path}"
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    payload = parsed
                    base_msg = str(parsed.get("message") or parsed.get("error") or msg)
                    top_up = parsed.get("topUp")
                    buy_url = top_up.get("buyUrl") if isinstance(top_up, dict) else None
                    msg = f"{base_msg} Top up: {buy_url}" if isinstance(buy_url, str) and buy_url not in base_msg else base_msg
            except Exception:
                if raw:
                    msg = f"{msg}: {raw[:200]}"
            raise PeopleSearchError(msg, status_code=exc.code, payload=payload) from exc
        except urllib.error.URLError as exc:
            raise PeopleSearchError(f"Network error calling {path}: {exc.reason}") from exc

    # ---- Core Search & Delivery ----

    def search_people(
        self,
        query: Optional[str] = None,
        *,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        page: Optional[str] = None,
        drop: Optional[List[str]] = None,
        pay_past_free: Optional[bool] = None,
        reference: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Free plain-English or structured people search returning total count and previews.

        Pass ``pay_past_free=True`` to spend 1 credit when the daily free search allowance is used up.
        """
        payload: Dict[str, Any] = {"entity": "people"}
        if query is not None:
            payload["query"] = query
        if filters is not None:
            payload["filters"] = filters
        if limit is not None:
            payload["limit"] = limit
        if page is not None:
            payload["page"] = page
        if drop is not None:
            payload["drop"] = drop
        if pay_past_free is not None:
            payload["payPastFree"] = bool(pay_past_free)
        if reference is not None:
            payload["reference"] = reference
        return self._request("POST", "/api/v1/search", body=payload)

    def search_companies(
        self,
        query: Optional[str] = None,
        *,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        page: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Free plain-English or structured company search."""
        payload: Dict[str, Any] = {"entity": "companies"}
        if query is not None:
            payload["query"] = query
        if filters is not None:
            payload["filters"] = filters
        if limit is not None:
            payload["limit"] = limit
        if page is not None:
            payload["page"] = page
        return self._request("POST", "/api/v1/search", body=payload)

    def deliver_people(
        self,
        query: Optional[str] = None,
        *,
        filters: Optional[Dict[str, Any]] = None,
        count: int = 5,
        page: Optional[str] = None,
        drop: Optional[List[str]] = None,
        with_email: Optional[bool] = None,
        new_only: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Unlock full profiles matching a query (1 credit each, +1 per verified work email).

        `new_only=True` skips people this account has unlocked before, so a script that runs on a
        schedule gets the next people each time.
        """
        payload: Dict[str, Any] = {"count": count}
        if with_email is not None:
            payload["withEmail"] = bool(with_email)
        if new_only is not None:
            payload["newOnly"] = bool(new_only)
        if query is not None:
            payload["query"] = query
        if filters is not None:
            payload["filters"] = filters
        if page is not None:
            payload["page"] = page
        if drop is not None:
            payload["drop"] = drop
        return self._request("POST", "/api/v1/deliver", body=payload)

    def people_at_companies(
        self,
        companies: List[Any],
        *,
        who: Optional[str] = None,
        query: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        per_company: Optional[int] = None,
        with_email: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Find the same role across up to 25 companies in one request (POST /api/v1/companies/people).

        Each entry in ``companies`` can be a string (website domain, LinkedIn company URL, or company name)
        or a dict with ``website``, ``linkedin_url``, or ``name``.
        """
        payload: Dict[str, Any] = {"companies": companies}
        if who is not None:
            payload["who"] = who
        if query is not None:
            payload["query"] = query
        if filters is not None:
            payload["filters"] = filters
        if per_company is not None:
            payload["perCompany"] = int(per_company)
        if with_email is not None:
            payload["withEmail"] = bool(with_email)
        return self._request("POST", "/api/v1/companies/people", body=payload)

    def find_hiring_manager(
        self,
        *,
        job: Optional[str] = None,
        company: Optional[str] = None,
        site: Optional[str] = None,
        place: Optional[str] = None,
        post: Optional[str] = None,
        wait: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Find the likely hiring manager for a job posting or role + company (free preview with reveal token)."""
        payload: Dict[str, Any] = {}
        if job is not None:
            payload["job"] = job
        if company is not None:
            payload["company"] = company
        if site is not None:
            payload["site"] = site
        if place is not None:
            payload["place"] = place
        if post is not None:
            payload["post"] = post
        if wait is not None:
            payload["wait"] = int(wait)
        return self._request("POST", "/api/v1/hiring-manager", body=payload)

    def reveal_profile(
        self,
        token: str,
        *,
        with_email: Optional[bool] = None,
        reference: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Reveal a single previewed profile by its preview token."""
        body: Dict[str, Any] = {"token": token}
        if with_email is not None:
            body["withEmail"] = bool(with_email)
        if reference is not None:
            body["reference"] = reference
        return self._request("POST", "/api/v1/reveal", body=body)

    def get_work_email(
        self,
        person_id: str,
        *,
        only_if_started: Optional[bool] = None,
        reference: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Fetch a verified work email for an already-unlocked profile ID."""
        body: Dict[str, Any] = {"id": person_id}
        if only_if_started is not None:
            body["onlyIfStarted"] = bool(only_if_started)
        if reference is not None:
            body["reference"] = reference
        return self._request("POST", "/api/v1/email", body=body)

    # ---- Single-Lookup Tools (/api/v1/tools) ----

    def run_tool(self, tool: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run any PeopleSearch.im tool by slug."""
        return self._request("POST", "/api/v1/tools", body={"tool": tool, "input": input_data})

    def find_work_email(self, firstname: str, lastname: str, company_or_domain: str) -> Dict[str, Any]:
        """Find and live-verify a person's work email by name and company or domain."""
        return self.run_tool(
            "work-email-finder",
            {"firstname": firstname, "lastname": lastname, "domainOrCompany": company_or_domain},
        )

    def verify_email(self, email: str) -> Dict[str, Any]:
        """Verify an email address in real time."""
        return self.run_tool("email-verifier", {"email": email})

    def reverse_email_lookup(self, email: str) -> Dict[str, Any]:
        """Find the professional profile behind a work email address."""
        return self.run_tool("reverse-email-lookup", {"email": email})

    def find_company_emails(self, domain_or_company: str) -> Dict[str, Any]:
        """Find role-based email addresses for a company domain or name."""
        return self.run_tool("email-finder", {"domainOrCompany": domain_or_company})

    def find_linkedin_profile(
        self,
        firstname: str,
        lastname: str,
        *,
        company_or_domain: Optional[str] = None,
        job_title: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Find a person's LinkedIn profile URL from their name and optional company or title."""
        inp: Dict[str, Any] = {"firstname": firstname, "lastname": lastname}
        if company_or_domain:
            inp["companyOrDomain"] = company_or_domain
        if job_title:
            inp["jobTitle"] = job_title
        return self.run_tool("linkedin-profile-finder", inp)

    def lookup_linkedin_profile(self, url: str) -> Dict[str, Any]:
        """Enrich a LinkedIn profile URL into structured JSON."""
        return self.run_tool("linkedin-profile-lookup", {"url": url})

    def find_linkedin_email(self, url: str) -> Dict[str, Any]:
        """Find the live-verified work email behind a LinkedIn profile URL."""
        return self.run_tool("linkedin-email-finder", {"url": url})

    def lookup_company(self, url: str) -> Dict[str, Any]:
        """Enrich a LinkedIn company URL into structured firmographics."""
        return self.run_tool("company-lookup", {"url": url})

    # ---- 24/7 Zero-Provider Public-Data Intelligence (/api/v1/tools/<tool>) ----

    def company_intel(self, domain: str) -> Dict[str, Any]:
        """Live 24/7 company & domain intelligence: contacts, tech stack, WHOIS, DNS/SPF/DMARC, jobs & directors (1 credit)."""
        return self._request("GET", "/api/v1/tools/company-intel", params={"domain": domain})

    def domain_whois(self, domain: str) -> Dict[str, Any]:
        """Authoritative RDAP/WHOIS registrar, creation date, domain age, expiry, nameservers & DNSSEC (1 credit)."""
        return self._request("GET", "/api/v1/tools/domain-whois", params={"domain": domain})

    def website_contacts(self, domain: str) -> Dict[str, Any]:
        """Live crawled public emails, phone numbers, social links & team LinkedIn URLs from a website (1 credit)."""
        return self._request("GET", "/api/v1/tools/website-contacts", params={"domain": domain})

    def tech_stack(self, domain: str) -> Dict[str, Any]:
        """Detect CMS, ecommerce, analytics, CRM, payments, CDN/hosting & JS frameworks on any live website (1 credit)."""
        return self._request("GET", "/api/v1/tools/tech-stack", params={"domain": domain})

    def email_provider(self, domain: str) -> Dict[str, Any]:
        """Audit live MX, SPF, DMARC, mail provider (Google/M365), security gateway & authorized senders (1 credit)."""
        return self._request("GET", "/api/v1/tools/email-provider", params={"domain": domain})

    def company_jobs(self, domain: str) -> Dict[str, Any]:
        """Pull live open job roles from Greenhouse, Lever, Ashby, Workable, Recruitee & SmartRecruiters (1 credit)."""
        return self._request("GET", "/api/v1/tools/company-jobs", params={"domain": domain})

    def impressum_lookup(self, domain: str) -> Dict[str, Any]:
        """Extract legal company name, managing directors, commercial register & VAT ID from public Impressum pages (1 credit)."""
        return self._request("GET", "/api/v1/tools/impressum-lookup", params={"domain": domain})

    def ssl_ct_lookup(self, domain: str) -> Dict[str, Any]:
        """Inspect live TLS certificate issuer, expiry countdown, SANs & Certificate Transparency subdomains (1 credit)."""
        return self._request("GET", "/api/v1/tools/ssl-ct-lookup", params={"domain": domain})

    def github_org_signals(self, domain: str) -> Dict[str, Any]:
        """Read public GitHub org repos, primary languages, followers & 30-day shipping velocity (1 credit)."""
        return self._request("GET", "/api/v1/tools/github-org-signals", params={"domain": domain})

    def sec_edgar_filings(self, domain: str) -> Dict[str, Any]:
        """Search official US SEC EDGAR Form D private funding notices and 10-K/S-1/8-K filings (1 credit)."""
        return self._request("GET", "/api/v1/tools/sec-edgar-filings", params={"domain": domain})

    # ---- Account, Billing & Contacts ----

    def credits(self) -> Dict[str, Any]:
        """Return the authenticated account's current credit balance."""
        return self._request("GET", "/api/v1/credits")

    def packs(self) -> Dict[str, Any]:
        """List live one-time credit packs and monthly rollover plans (public)."""
        return self._request("GET", "/api/v1/packs")

    def checkout(self, *, pack: Optional[str] = None, plan: Optional[str] = None) -> Dict[str, Any]:
        """Open a 1-click Stripe Checkout URL for the API key's account."""
        body: Dict[str, Any] = {"plan": plan} if plan else {"pack": pack or "starter"}
        return self._request("POST", "/api/v1/checkout", body=body)

    def contacts(self, *, limit: Optional[int] = None, with_email: Optional[bool] = None) -> Dict[str, Any]:
        """List unlocked contacts on the authenticated account."""
        params: Dict[str, Any] = {"limit": limit}
        if with_email is not None:
            params["withEmail"] = "true" if with_email else "false"
        return self._request("GET", "/api/v1/contacts", params=params)

    def usage(
        self,
        *,
        since: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Return credit usage history and per-reference breakdowns for the authenticated account."""
        return self._request("GET", "/api/v1/usage", params={"since": since, "limit": limit, "page": page})

    def removals(self, *, since: Optional[str] = None, limit: Optional[int] = None) -> Dict[str, Any]:
        """List privacy opt-out / suppression notices affecting contacts unlocked by this account."""
        return self._request("GET", "/api/v1/removals", params={"since": since, "limit": limit})

    def check_removals(self, people: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check a batch of people (by email, linkedin_url, or id) against the live suppression list."""
        return self._request("POST", "/api/v1/removals/check", body={"people": people})

    def request_removal(self, person: Dict[str, Any]) -> Dict[str, Any]:
        """Submit a profile removal / opt-out request (by email, linkedin_url, or id)."""
        return self._request("POST", "/api/v1/removals", body=person)

    # ---- Agent Helper ----

    def run_openai_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool call matching one of OPENAI_TOOLS (kept for 0.2/0.3 code; new code uses peoplesearch.tools)."""
        if name == "search_people":
            return self.search_people(
                arguments["query"],
                limit=arguments.get("limit"),
                pay_past_free=arguments.get("pay_past_free"),
            )
        if name == "deliver_people":
            return self.deliver_people(
                arguments["query"],
                count=arguments.get("count", 5),
                with_email=bool(arguments.get("with_email", True)),
                new_only=arguments.get("new_only"),
            )
        if name == "find_people_at_companies":
            return self.people_at_companies(
                arguments["companies"],
                who=arguments.get("who"),
                query=arguments.get("query"),
                per_company=arguments.get("per_company"),
                with_email=arguments.get("with_email"),
            )
        if name == "find_work_email":
            return self.find_work_email(
                arguments["firstname"],
                arguments["lastname"],
                arguments["company_or_domain"],
            )
        if name == "lookup_linkedin_profile":
            return self.lookup_linkedin_profile(arguments["url"])
        if name == "verify_email":
            return self.verify_email(arguments["email"])
        raise ValueError(f"Unknown PeopleSearch tool: {name}")
