#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #7 (healthcare practice mgmt / food & hospitality / ecommerce / CRM & groupware / association & membership / facility / e-learning).

Rotates off bank #6 (vertical SaaS / SMB ERP / hospitality / field-service).
Targets repos whose contributors are founders / SMB owners / independent
consultants in niches NOT yet mined: medical & veterinary practice management
(openemr, lh-ehr, openmrs, OpenVPMS), local-food & food-co-op marketplaces,
hospitality booking (QloApps), unmined ecommerce (Sylius, Shopware, nopCommerce,
thirtybees), SMB CRM/groupware (Krayin, tine20, EGroupware), association &
membership mgmt (ChurchCRM, Tendenci, Galette), facility/asset mgmt (openMAINT),
and e-learning for training centers (Chamilo, ILIAS).

Deduped against banks 1-6. Parallel clone (ThreadPoolExecutor 6 workers,
--depth 120 --filter=blob:none), git log --all --format='%an <%ae>'.
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (pg, valid_email, valid_person_name, name_from_email_local, insert)

BANK = [
    # Medical / veterinary practice management (SMB clinic owners)
    "openemr/openemr",
    "LibreHealthIO/lh-ehr",
    "openmrs/openmrs-core",
    "OpenVPMS/OpenVPMS",
    # Local food / food-co-op marketplaces & hospitality booking
    "openfoodnetwork/openfoodnetwork",
    "foodcoops/foodcoops",
    "qloapps/qloapps",
    # E-commerce (unmined)
    "sylius/sylius",
    "shopware/shopware",
    "nopSolutions/nopCommerce",
    "thirtybees/thirtybees",
    # SMB CRM / groupware
    "krayin/laravel-crm",
    "tine20/tine20",
    "EGroupware/egroupware",
    # Association / membership / nonprofit
    "ChurchCRM/CRM",
    "tendenci/tendenci",
    "galette/galette",
    # Facility / asset management
    "openmaint/openmaint",
    # E-learning (SMB training centers)
    "chamilo/chamilo-lms",
    "ILIAS-eLearning/ILIAS",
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


def company_first_guard(raw_name, email):
    """Reject 'CompanyName First Last' git-author names (Aug 14 cron #6)."""
    words = [w for w in re.split(r'[\s]+', raw_name.strip()) if w.isalpha()]
    if len(words) < 2:
        return False
    try:
        domain = email.split('@')[1].lower()
    except IndexError:
        return False
    root = domain.split('.')[0].replace('-', '').replace('_', '')
    return words[0].lower() == root and len(root) >= 4


def clone_one(repo, workdir, depth=120):
    name = repo.replace("/", "__")
    dest = os.path.join(workdir, name)
    url = f"https://github.com/{repo}.git"
    r = subprocess.run(["git", "clone", "--quiet", "--depth", str(depth),
                        "--filter=blob:none", url, dest],
                       capture_output=True, text=True, timeout=220)
    if r.returncode != 0:
        return repo, f"CLONE_FAIL: {r.stderr.strip()[:110]}", []
    log = subprocess.run(["git", "-C", dest, "log", "--all",
                          "--format=%an <%ae>"], capture_output=True,
                         text=True, timeout=90)
    lines = log.stdout.splitlines()
    return repo, f"ok ({len(lines)} author lines)", lines


def main():
    workdir = "/tmp/bizcredit_repos7"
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
        name = name_from_email_local(email) if company_first_guard(raw_name, email) else None
        name = name or split_name(raw_name) or name_from_email_local(email)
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
