#!/usr/bin/env python3
"""Company list to contacts: a CSV of companies in, the people at each with their work emails out.

  export PEOPLESEARCH_API_KEY=sk_sift_...      # free key: https://peoplesearch.im/developers
  python3 company_list_to_contacts.py companies.csv --who "Founder, CEO or owner" --per 2 > contacts.csv

companies.csv: one company a row. A header column named LinkedIn, Website, Domain or Company is used
(in that order); without one, the first column. Python 3.8+, standard library only.
Searching is free. Each person costs 1 credit, their email 1 more, refunded when none is found.
A company where nobody holds the role is skipped and costs nothing. Out of credits: it stops and says where.
"""
import argparse, csv, json, os, sys, time, urllib.error, urllib.request

API = "https://peoplesearch.im/api/v1"
KEY = os.environ.get("PEOPLESEARCH_API_KEY", "")
COLUMNS = ("linkedin", "linkedin url", "company linkedin url", "website", "domain", "company website",
           "company domain", "url", "company", "company name", "account name", "organization")


def call(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": "Bearer " + KEY, "Content-Type": "application/json",
        "User-Agent": "peoplesearch-company-list/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {}


def companies(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.reader(f) if any(c.strip() for c in r)]
    if not rows:
        return
    header = [h.strip().lower() for h in rows[0]]
    cols = [header.index(c) for c in COLUMNS if c in header]
    for row in rows[1:] if cols else rows:
        picks = [row[i].strip() for i in cols if i < len(row) and row[i].strip()] or [row[0].strip()]
        if picks[0]:
            yield picks[0]


def main():
    ap = argparse.ArgumentParser(description="The people at each company of a CSV, with their work emails.")
    ap.add_argument("csv")
    ap.add_argument("--who", default="Founder, CEO or owner", help="who to find at each company, in plain words")
    ap.add_argument("--per", type=int, default=2, help="people at each company (1-10)")
    args = ap.parse_args()
    if not KEY:
        sys.exit("Set PEOPLESEARCH_API_KEY first (a free key: https://peoplesearch.im/developers).")
    out = csv.writer(sys.stdout)
    out.writerow(["company_on_list", "name", "title", "company", "website", "location", "linkedin", "email", "email_status"])
    for company in companies(args.csv):
        query = args.who + " at " + company
        status, found = call("/search", {"query": query})
        dropped = set(found.get("relaxed") or [])
        if not found.get("ok") or not found.get("total"):
            print(company + ": nobody found", file=sys.stderr)
            continue
        if dropped & {"currentJobTitle", "keyword", "currentCompanyName", "currentCompanyWebsite", "currentCompanyId"}:
            print(company + ": nobody in that role, skipped", file=sys.stderr)
            continue
        count = max(1, min(args.per, 10, found["total"]))
        status, got = call("/deliver", {"query": query, "count": count, "withEmail": True, "searchId": found.get("searchId")})
        if status == 402:
            print("Out of credits at " + company + ": buy a pack at https://peoplesearch.im/pricing and run the rest.", file=sys.stderr)
            break
        if not got.get("ok"):
            print(company + ": " + str(got.get("error", "no answer")), file=sys.stderr)
            continue
        for item in got.get("profiles", []):
            p, tries = item["profile"], 0
            email, state = p.get("email"), p.get("emailStatus")
            while state == "searching" and tries < 10:
                time.sleep(3)
                tries += 1
                _, e = call("/email", {"id": item["id"]})
                email, state = e.get("email"), e.get("emailStatus", state)
            out.writerow([company, p.get("name"), p.get("title"), p.get("company"), p.get("companyWebsite"),
                          p.get("location"), p.get("linkedinUrl"), email if state in ("found", "unconfirmed") else "", state])
        sys.stdout.flush()


if __name__ == "__main__":
    main()
