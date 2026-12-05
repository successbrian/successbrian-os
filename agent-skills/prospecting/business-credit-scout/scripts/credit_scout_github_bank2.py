#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining fallback (fresh bank, Aug 14 cron).

Clones a fresh bank of payroll/POS/expense/commerce repos, extracts committer
names+emails via `git log --all --format='%an <%ae>'`, filters with the v3
helpers, dedups via the indexed per-candidate email check, inserts via the
two-step INSERT + SELECT id pattern.
"""
import os, re, sys, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (pg, valid_email, valid_person_name, name_from_email_local, insert)

BANK = [
    "frappe/hrms", "horilla-opensource/horilla", "odoo/odoo",
    "actualbudget/actual", "maybe-finance/maybe", "hledger/hledger",
    "ledger/ledger", "gnucash/gnucash",
    "saleor/saleor", "vendure-ecommerce/vendure", "bagisto/bagisto",
    "medusajs/medusa", "reactioncommerce/reaction", "prestashop/prestashop",
    "opencart/opencart", "woocommerce/woocommerce", "shuup/shuup",
    "aimeos/aimeos", "oscarcommerce/django-oscar", "solidusio/solidus",
    "spree/spree", "microweber/microweber",
    "killbill/killbill-idea", "getlago/lago", "firefly-iii/data-importer",
]

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot")

def split_name(raw):
    raw = raw.strip()
    low = raw.lower()
    if any(t in low for t in BOT_TOKENS):
        return None
    raw = re.sub(r'\([^)]*\)', '', raw)  # strip (bot), (CI), etc.
    raw = re.sub(r'<[^>]*>', '', raw).strip()
    words = [w for w in re.split(r'[\s]+', raw) if w.isalpha()]
    if len(words) >= 2:
        first, last = words[0], words[-1]
        if valid_person_name(first, last):
            return first.capitalize(), last.capitalize()
    return None

def main():
    seen = {}
    workdir = "/tmp/bizcredit_repos"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir, exist_ok=True)
    for repo in BANK:
        name = repo.replace("/", "__")
        dest = os.path.join(workdir, name)
        url = f"https://github.com/{repo}.git"
        r = subprocess.run(["git", "clone", "--quiet", "--depth", "40",
                            "--filter=blob:none", url, dest],
                           capture_output=True, text=True, timeout=120)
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
    for email, raw_name in seen.items():
        name = split_name(raw_name) or name_from_email_local(email)
        if not name:
            skipped += 1
            continue
        first, last = name
        pid, status = insert(first, last, email, 'github-repo')
        if pid:
            inserted += 1
            print(f"  + {first} {last} <{email}> id={pid}")
        else:
            skipped += 1

    print(f"\n==== RESULT ====\nInserted: {inserted} | Skipped: {skipped}")

if __name__ == "__main__":
    main()
