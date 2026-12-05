#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #4 (microfinance/fintech/open-banking/no-code/POS/CRM).

Rotates off the lending/fintech/bookkeeping/ERP bank (#3). Targets repos whose
contributors are founders/SMB owners/consultants in the business-finance space:
microfinance (Apache Fineract), open banking (OBP), invoicing, no-code/internal
tools, POS, helpdesk/CRM. 152 net leads on Aug 14 cron #4.

BARE_BOT extends the BOT_TOKENS check to catch standalone-word bot names
("Frappe Bot", "Cursor Agent", "Auto Walle") that the `[bot]`-suffix list misses.
"""
import os, re, sys, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (pg, valid_email, valid_person_name, name_from_email_local, insert)

BANK = [
    "apache/fineract",
    "openbankproject/OBP-API",
    "invoiceplane/InvoicePlane",
    "simpleinvoices/simpleinvoices",
    "frappe/books",
    "erxes/erxes",
    "nocodb/nocodb",
    "baserow/baserow",
    "tooljet/ToolJet",
    "appsmithorg/appsmith",
    "budibase/budibase",
    "uniCenta/oPOS",
    "vikunja-io/vikunja",
    "finos/legend-engine",
    "zammad/zammad",
    "freescout-helpdesk/freescout",
    "chatwoot/chatwoot",
    "trytond/trytond",
]

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot"}

def split_name(raw):
    raw = raw.strip()
    low = raw.lower()
    if any(t in low for t in BOT_TOKENS):
        return None
    raw = re.sub(r'\([^)]*\)', '', raw)
    raw = re.sub(r'<[^>]*>', '', raw).strip()
    words = [w for w in re.split(r'[\s]+', raw) if w.isalpha()]
    if len(words) >= 2:
        first, last = words[0], words[-1]
        if last.lower() in BARE_BOT or first.lower() in BARE_BOT:
            return None
        if valid_person_name(first, last):
            return first.capitalize(), last.capitalize()
    return None

def main():
    seen = {}
    workdir = "/tmp/bizcredit_repos4"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir, exist_ok=True)
    for repo in BANK:
        name = repo.replace("/", "__")
        dest = os.path.join(workdir, name)
        url = f"https://github.com/{repo}.git"
        r = subprocess.run(["git", "clone", "--quiet", "--depth", "150",
                            "--filter=blob:none", url, dest],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            print(f"[!] clone fail {repo}: {r.stderr.strip()[:120]}")
            continue
        log = subprocess.run(["git", "-C", dest, "log", "--all",
                              "--format=%an <%ae>"], capture_output=True,
                             text=True, timeout=60)
        lines = log.stdout.splitlines()
        print(f"[*] {repo}: {len(lines)} author lines")
        for line in lines:
            m = re.match(r'^(.*?)\s*<([^>]+)>$', line)
            if not m:
                continue
            raw_name, email = m.group(1), m.group(2).strip().lower()
            if not valid_email(email):
                continue
            if email not in seen:
                seen[email] = raw_name
            elif not seen[email].strip():
                seen[email] = raw_name

    print(f"[*] total unique valid emails: {len(seen)}")
    inserted, skipped = 0, 0
    results = []
    for email, raw_name in seen.items():
        name = split_name(raw_name) or name_from_email_local(email)
        if not name:
            skipped += 1
            continue
        first, last = name
        pid, status = insert(first, last, email, 'github-repo')
        if pid:
            inserted += 1
            results.append((pid, first, last, email))
            print(f"  + {first} {last} <{email}> id={pid}")
        else:
            skipped += 1

    print(f"\n==== RESULT ====\nInserted: {inserted} | Skipped: {skipped}")
    for pid, first, last, email in results:
        print(f"  {pid}\t{first} {last}\t{email}")

if __name__ == "__main__":
    main()
