#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #5 (CRM/marketing-automation/PM/scheduling/BI/e-signature/newsletter).

Rotates off bank #4 (microfinance/open-banking/no-code/POS/CRM) and the e-commerce
banks (#2) and lending/ERP banks (#3). Targets repos whose contributors are
founders/SMB owners/consultants in niches NOT yet mined: marketing automation
(Mautic), CRM (EspoCRM/YetiForce/Corteza), project management (OpenProject/Kanboard/
Taiga/Redmine), scheduling (cal.com/Easy!Appointments), BI (Metabase), e-signature
(Documenso), newsletter (listmonk/Mailtrain), invoicing (SolidInvoice), IT service
mgmt (GLPI), helpdesk (osTicket), forms (Formbricks), payments (OpenCollective).

Parallel clone (ThreadPoolExecutor) keeps wall time under the execute_code 5-min cap.
BARE_BOT extends the BOT_TOKENS check to catch standalone-word bot names.
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (pg, valid_email, valid_person_name, name_from_email_local, insert)

BANK = [
    "mautic/mautic",
    "espocrm/espocrm",
    "yetiforcecompany/yetiforcecrm",
    "openproject/openproject",
    "kanboard/kanboard",
    "taigaio/taiga",
    "redmine/redmine",
    "calcom/cal.com",
    "easyappointments/easyappointments",
    "listmonk/listmonk",
    "mailtrain-org/mailtrain",
    "documenso/documenso",
    "metabase/metabase",
    "opencollective/opencollective",
    "solidinvoice/solidinvoice",
    "glpi-project/glpi",
    "osticket/osTicket",
    "formbricks/formbricks",
]

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot", "weblate", "crowdin")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot", "auto"}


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


def clone_one(repo, workdir, depth=100):
    name = repo.replace("/", "__")
    dest = os.path.join(workdir, name)
    url = f"https://github.com/{repo}.git"
    r = subprocess.run(["git", "clone", "--quiet", "--depth", str(depth),
                        "--filter=blob:none", url, dest],
                       capture_output=True, text=True, timeout=200)
    if r.returncode != 0:
        return repo, f"CLONE_FAIL: {r.stderr.strip()[:100]}", []
    log = subprocess.run(["git", "-C", dest, "log", "--all",
                          "--format=%an <%ae>"], capture_output=True,
                         text=True, timeout=90)
    lines = log.stdout.splitlines()
    return repo, f"ok ({len(lines)} author lines)", lines


def main():
    workdir = "/tmp/bizcredit_repos5"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir, exist_ok=True)

    seen = {}
    repo_status = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(clone_one, repo, workdir): repo for repo in BANK}
        for fut in as_completed(futs):
            repo, status, lines = fut.result()
            repo_status.append((repo, status))
            print(f"[*] {repo}: {status}", flush=True)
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

    print(f"[*] total unique valid emails: {len(seen)}", flush=True)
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
            print(f"  + {first} {last} <{email}> id={pid}", flush=True)
        else:
            skipped += 1

    print(f"\n==== RESULT ====\nInserted: {inserted} | Skipped: {skipped}", flush=True)
    for pid, first, last, email in results:
        print(f"  {pid}\t{first} {last}\t{email}", flush=True)


if __name__ == "__main__":
    main()
