"""Command-line interface for PeopleSearch.im."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .client import PeopleSearchClient, PeopleSearchError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="peoplesearch",
        description="PeopleSearch.im CLI: plain-English B2B people search, LinkedIn lookup, and verified work emails.",
    )
    parser.add_argument("--api-key", help="API key (defaults to PEOPLESEARCH_API_KEY env var)")
    parser.add_argument("--base-url", default="https://peoplesearch.im", help="API base URL")

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Free plain-English B2B people search")
    p_search.add_argument("query", help="Plain-English query")
    p_search.add_argument("--limit", type=int, default=None)
    p_search.add_argument("--pay-past-free", action="store_true", help="Spend 1 credit once daily free search limit is reached")

    p_deliver = sub.add_parser("deliver", help="Unlock profiles (1 credit each)")
    p_deliver.add_argument("query", help="Plain-English query")
    p_deliver.add_argument("--count", type=int, default=5)
    p_deliver.add_argument("--with-email", action="store_true")
    p_deliver.add_argument("--new-only", action="store_true", help="Skip people already unlocked by this account")

    p_batch = sub.add_parser("company-people", help="Find the same role across up to 25 companies in one call")
    p_batch.add_argument("companies", nargs="+", help="Company domains, LinkedIn URLs, or names (up to 25)")
    p_batch.add_argument("--who", default=None, help="Role to find at each company (e.g. 'VP Sales')")
    p_batch.add_argument("--per", type=int, default=2, help="People per company (1-10, default 2)")
    p_batch.add_argument("--with-email", action="store_true", help="Include live-verified work emails")

    p_hm = sub.add_parser("hiring-manager", help="Find the likely hiring manager for a job posting or role + company")
    p_hm.add_argument("--job", default=None)
    p_hm.add_argument("--company", default=None)
    p_hm.add_argument("--site", default=None)
    p_hm.add_argument("--place", default=None)
    p_hm.add_argument("--post", default=None)

    p_usage = sub.add_parser("usage", help="Show recent credit usage")
    p_usage.add_argument("--since", default=None)
    p_usage.add_argument("--limit", type=int, default=None)
    p_usage.add_argument("--page", type=int, default=None)

    p_email = sub.add_parser("email", help="Find verified work email by name and company")
    p_email.add_argument("--first", required=True)
    p_email.add_argument("--last", required=True)
    p_email.add_argument("--company", required=True)

    p_verify = sub.add_parser("verify", help="Verify an email address in real time")
    p_verify.add_argument("email")

    p_li = sub.add_parser("linkedin", help="Look up a LinkedIn profile URL")
    p_li.add_argument("url")

    p_co = sub.add_parser("company", help="Look up a LinkedIn company URL")
    p_co.add_argument("url")

    sub.add_parser("credits", help="Show credit balance")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    client = PeopleSearchClient(api_key=args.api_key, base_url=args.base_url)

    try:
        if args.command == "search":
            out = client.search_people(args.query, limit=args.limit, pay_past_free=True if args.pay_past_free else None)
        elif args.command == "deliver":
            out = client.deliver_people(
                args.query,
                count=args.count,
                with_email=args.with_email,
                new_only=True if args.new_only else None,
            )
        elif args.command == "company-people":
            out = client.people_at_companies(
                args.companies,
                who=args.who,
                per_company=args.per,
                with_email=args.with_email,
            )
        elif args.command == "hiring-manager":
            out = client.find_hiring_manager(
                job=args.job,
                company=args.company,
                site=args.site,
                place=args.place,
                post=args.post,
            )
        elif args.command == "usage":
            out = client.usage(since=args.since, limit=args.limit, page=args.page)
        elif args.command == "email":
            out = client.find_work_email(args.first, args.last, args.company)
        elif args.command == "verify":
            out = client.verify_email(args.email)
        elif args.command == "linkedin":
            out = client.lookup_linkedin_profile(args.url)
        elif args.command == "company":
            out = client.lookup_company(args.url)
        elif args.command == "credits":
            out = client.credits()
        else:
            parser.error(f"Unknown command: {args.command}")
            return 2
    except PeopleSearchError as exc:
        print(json.dumps({"error": str(exc), "status_code": exc.status_code}), file=sys.stderr)
        return 1

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
