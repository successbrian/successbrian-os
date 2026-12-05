#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, bank #26.

Theme: post-OCA/post-selfhost pivot #4 — fresh Accounting/ERP/CRM/POS/restaurant/
property-management/warehouse/logistics/church repos surfaced via GitHub search API
(Aug 22). All repos verified NOT present in any prior bank's clone list via
list_mined_repos.py. Establisher business-owner-facing software => committers are
bookkeepers, integrators, SMB operators, and indie founders.

Founder-grade gate (bank #22/#23/#24/#25): only insert leads whose surname matches a
personal domain (grade 3) or whose name appears in a first.last free-mail local (grade 2).

Full-history clone (--filter=blob:none --no-checkout, NO --depth) as validated since
bank #17. encoding='utf-8', errors='replace' on clone/log subprocess calls (bank #24 fix).
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

BANK = [
    # Accounting / ERP / CRM (strongest business-owner signal: bookkeepers, accountants,
    # integrators, SMB operators)
    "aureuserp/aureuserp",          # ERP — 11.7k stars
    "idurar/idurar-erp-crm",        # ERP/CRM/accounting — 8.7k stars
    "django-crm/django-crm",        # CRM — 2.4k stars
    "crbnos/carbon",                # manufacturing ERP/MES/QMS — 2.4k stars
    "webvella/webvella-erp",        # ERP/CRM — 1.5k stars
    "linxhq/linxbooks",             # accounting — 107 stars
    # Invoicing / billing / subscription
    "invoiceshelf/invoiceshelf",    # invoicing — 1.8k stars
    "panshak/accountill",           # invoicing — 1.7k stars
    "meteroid-oss/meteroid",        # billing/subscription — 1.2k stars
    "vteams/open-source-billing",   # billing — 770 stars
    "lanij/invoice-dragon",         # invoicing — 712 stars
    # POS / restaurant
    "tastyigniter/tastyigniter",    # restaurant mgmt — 3.7k stars
    "lakasir/lakasir",              # POS — 899 stars
    "fahimanzamdip/triangle-pos",   # POS/inventory — 867 stars
    "bailabs/tailpos",              # POS — 664 stars
    "evan361425/flutter-pos-system",# POS — 596 stars
    "pizzaql/pizzaql",              # pizza restaurant — 713 stars
    "ury-erp/ury",                  # restaurant mgmt — 336 stars
    # Property / warehouse / logistics / church
    "java110/microcommunity",       # property mgmt — 950 stars
    "fjyktec/modernwms",            # warehouse mgmt — 1.7k stars
    "emoss08/trenova",              # TMS — 69 stars
    "churchapps/b1admin",           # church mgmt — 145 stars
]

FREE_MAIL = {"gmail.com", "proton.me", "protonmail.com", "outlook.com", "yahoo.com",
             "hotmail.com", "icloud.com", "fastmail.com", "hey.com", "pm.me", "live.com",
             "gmx.com", "gmx.de", "web.de", "aol.com", "zoho.com", "mail.com", "tutanota.com"}

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot", "weblate", "crowdin", "transifex",
              "dependabot-preview", "azure-pipelines", "travis-ci", "circleci",
              "transbot")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot", "auto", "ci"}
BOT_LOCAL_SUFFIX = ("+ci", "+bot", "+build", "+deploy", "+release", "+robot",
                    "+automation", "+ops", "+actions")
BARE_ROLE = {"code", "commits", "forums", "issues", "github", "git", "build", "ci"}
BARE_EMAIL_LOCAL = {"ci", "cd", "ops", "dev", "build", "deploy", "release",
                    "staging", "qa", "git", "github", "code", "commits",
                    "forums", "issues", "bot", "agent", "automation", "auto",
                    "admin", "test", "user", "noreply", "no-reply",
                    "scripty", "nightly", "jenkins", "buildbot", "l10n",
                    "weblate", "wablate", "hwlate", "localizer", "transbot"}
JUNK_EXTRA = {"deluxe", "retronica", "stooner", "jpdroid", "mesmo",
              "nightly", "jenkins", "buildbot", "l10n", "scripty",
              "weblate", "localizer", "transbot", "daemon", "horseshoe",
              "bookstore", "dark", "assazi"}

UNI_HOSTS = {"utoronto.ca", "uni-muenster.de", "uudoon.in", "uni-ulm.de",
             "uni-freiburg.de", "uni-tuebingen.de", "uni-hamburg.de",
             "uni-bonn.de", "uni-koeln.de", "rwth-aachen.de"}


def is_bot_email(email):
    local = email.split('@')[0].lower()
    domain = email.split('@')[1].lower()
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    if 'weblate' in local or 'transbot' in local or 'localizer' in local:
        return True
    if 'weblate' in domain or 'transifex' in domain or 'crowdin' in domain:
        return True
    base = local.split('+')[0]
    if base in BARE_EMAIL_LOCAL:
        return True
    return False


def is_university_email(email):
    d = email.split('@')[1].lower()
    if d in UNI_HOSTS or d.endswith(tuple('.' + h for h in UNI_HOSTS)):
        return True
    if d.split('.')[0].startswith(('uni-', 'u-')):
        return True
    return False


def first_name_vowel_ok(first):
    fl = first.lower()
    if len(fl) >= 3 and not any(c in 'aeiou' for c in fl):
        return False
    return True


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
        if last.lower() in BARE_ROLE or first.lower() in BARE_ROLE:
            return None
        if last.lower() in JUNK_EXTRA or first.lower() in JUNK_EXTRA:
            return None
        if not first_name_vowel_ok(first):
            return None
        if valid_person_name(first, last):
            return first.capitalize(), last.capitalize()
    return None


def company_first_guard(raw_name, email):
    words = [w for w in re.split(r'[\s]+', raw_name.strip()) if w.isalpha()]
    if len(words) < 2:
        return False
    try:
        domain = email.split('@')[1].lower()
    except IndexError:
        return False
    root = domain.split('.')[0].replace('-', '').replace('_', '')
    return words[0].lower() == root and len(root) >= 4


def surname_in_email(surname, email):
    s = surname.lower()
    if len(s) < 3:
        return True
    return s in email.lower()


def founder_grade(first, last, email):
    """Rank business-owner signal. 3=personal domain (surname in domain),
    2=first.last free-mail, 1=surname in free-mail local, 0=company/no signal."""
    try:
        local, domain = email.split('@')
    except ValueError:
        return 0
    domain_l = domain.lower()
    local_l = local.lower().split('+')[0]
    first_l = first.lower()
    last_l = last.lower()
    if last_l and len(last_l) >= 3 and last_l in domain_l:
        return 3
    if domain_l in FREE_MAIL:
        if '.' in local_l or '_' in local_l:
            if last_l and len(last_l) >= 3 and last_l in local_l:
                return 2
            if first_l and len(first_l) >= 3 and first_l in local_l:
                return 2
        if last_l and len(last_l) >= 3 and last_l in local_l:
            return 1
    return 0


def clone_one(repo, workdir):
    name = repo.replace("/", "__")
    dest = os.path.join(workdir, name)
    url = f"https://github.com/{repo}.git"
    r = subprocess.run(["git", "clone", "--quiet", "--filter=blob:none",
                        "--no-checkout", url, dest],
                       capture_output=True, text=True, encoding='utf-8',
                       errors='replace', timeout=500)
    if r.returncode != 0:
        err = r.stderr.strip()[:120]
        if "could not read Username" in err:
            err = "REPO_GONE (auth prompt)"
        return repo, f"CLONE_FAIL: {err}", []
    log = subprocess.run(["git", "-C", dest, "log", "--all",
                          "--format=%an <%ae>"], capture_output=True,
                         text=True, encoding='utf-8', errors='replace',
                         timeout=300)
    lines = log.stdout.splitlines()
    return repo, f"ok ({len(lines)} author lines)", lines


def main():
    workdir = "/tmp/bizcredit_repos26"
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
                if is_bot_email(email):
                    continue
                if is_university_email(email):
                    continue
                if email not in seen:
                    seen[email] = raw_name
                elif not seen[email].strip():
                    seen[email] = raw_name

    print(f"[*] total unique valid emails: {len(seen)}", flush=True)

    candidates = []
    for email, raw_name in seen.items():
        name = name_from_email_local(email) if company_first_guard(raw_name, email) else None
        if not name:
            disp = split_name(raw_name)
            email_name = name_from_email_local(email)
            if disp and email_name and disp != email_name and not surname_in_email(disp[1], email):
                name = email_name
            else:
                name = disp or email_name
        if not name:
            continue
        first, last = name
        if first.lower() in BARE_ROLE or last.lower() in BARE_ROLE:
            continue
        if first.lower() in JUNK_EXTRA or last.lower() in JUNK_EXTRA:
            continue
        if not first_name_vowel_ok(first):
            continue
        grade = founder_grade(first, last, email)
        if grade >= 2:
            candidates.append((grade, first, last, email, raw_name))

    candidates.sort(key=lambda x: (-x[0], x[3]))
    print(f"[*] founder-grade candidates (grade>=2): {len(candidates)}", flush=True)

    MAX_INSERT = 20
    inserted, skipped = 0, 0
    results = []
    for grade, first, last, email, raw_name in candidates[:MAX_INSERT]:
        pid, status = insert(first, last, email, 'github-repo')
        if pid:
            inserted += 1
            results.append((pid, grade, first, last, email))
            print(f"  + [{grade}] {first} {last} <{email}> id={pid}", flush=True)
        else:
            skipped += 1

    print(f"\n==== RESULT ====\nInserted: {inserted} | Skipped(exists/err): {skipped}", flush=True)
    for pid, grade, first, last, email in results:
        print(f"  {pid}\t[{grade}]\t{first} {last}\t{email}", flush=True)


if __name__ == "__main__":
    main()
