#!/usr/bin/env python3
"""Company list to contacts: a CSV of companies in, the people at each with their work emails out.

  export PEOPLESEARCH_API_KEY=sk_sift_...      # free key: https://peoplesearch.im/developers
  python3 company_list_to_contacts.py companies.csv --who "Founder, CEO or owner" --per 2 > contacts.csv

companies.csv: one company a row. A header column named LinkedIn, Website, Domain or Company is used
(in that order); without one, the first column. Python 3.8+, standard library only.
Each person costs 1 credit, their email 1 more, refunded when none is found. Nobody there who does the job: free.
People you already have are free, so run the same list again next month and pay only for who is new.
What it could not finish (credits ran out, no answer) is listed at the end: run it again on those companies.
"""
import argparse, csv, json, os, sys, time, urllib.error, urllib.request

API = "https://peoplesearch.im/api/v1"
KEY = os.environ.get("PEOPLESEARCH_API_KEY", "")
AT_ONCE = 25  # companies in one call
COLUMNS = ("linkedin", "linkedin url", "company linkedin url", "website", "domain", "company website",
           "company domain", "url", "company", "company name", "account name", "organization")


def call(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": "Bearer " + KEY, "Content-Type": "application/json",
        "User-Agent": "peoplesearch-company-list/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {}
    except (OSError, ValueError):  # no connection, or no whole answer
        return 0, {}


def say(*words, sep=" "):
    print(*words, sep=sep, file=sys.stderr, flush=True)


def with_email(item):
    """The person's email, waiting a little for a lookup still under way."""
    p, tries = item["profile"], 0
    email, state = p.get("email"), p.get("emailStatus")
    while state == "searching" and tries < 10:
        time.sleep(3)
        tries += 1
        _, e = call("/email", {"id": item["id"]})
        email, state = e.get("email"), e.get("emailStatus", state)
    return (email if state in ("found", "unconfirmed") else ""), state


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
    todo, quiet = list(dict.fromkeys(companies(args.csv))), 0
    while todo:
        batch, rest = todo[:AT_ONCE], todo[AT_ONCE:]
        status, got = call("/companies/people", {"companies": batch, "who": args.who,
                                                 "perCompany": max(1, min(args.per, 10)), "withEmail": True})
        if status in (400, 401, 403):
            sys.exit(got.get("message") or "Refused (" + str(status) + "): check your API key.")
        left = got.get("left", batch) if got.get("ok") or status == 402 else batch
        broke = status == 402 or got.get("stopped") == "credits"
        quiet = quiet + 1 if len(left) >= len(batch) else 0
        stop = broke or quiet >= 5
        for r in got.get("results", []):
            if r["company"] in left and not stop:
                continue  # sent again in the next call; people already paid for are free then
            for item in r["people"]:
                p = item["profile"]
                email, state = with_email(item)
                out.writerow([r["company"], p.get("name"), p.get("title"), p.get("company"), p.get("companyWebsite"),
                              p.get("location"), p.get("linkedinUrl"), email, state])
            if not r["people"] and r["state"] != "left":
                say(r["company"] + ":", r.get("note") or "nobody found")
        sys.stdout.flush()
        todo = left + rest
        if stop:
            say("\nStopped:", "out of credits. Buy a pack at https://peoplesearch.im/pricing" if broke else got.get("message") or "no answer")
            say("Not finished, run it again on these " + str(len(todo)) + ":", *todo, sep="\n")
            break
        if quiet:
            say(got.get("message") or "No answer yet.", "Trying again in a minute.")
            time.sleep(60)


if __name__ == "__main__":
    main()
