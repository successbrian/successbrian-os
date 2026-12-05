#!/usr/bin/env python3
"""Business Credit Scout - GitHub repo mining bank #47.
Fresh business-credit/invoicing/accounting repos + enhanced name extraction.
"""
import os, re, sys, subprocess, json, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, name_from_about, insert)

BANK = [
    "VonHoltenCodes/SlowBooks-Pro-2026",
    "Montte-erp/montte-nx",
    "HairdresserKnife/bigcapital-accounting",
    "api-evangelist/mercantile",
    "api-evangelist/crs-credit-api",
    "api-evangelist/cortera",
    "captainpragmatic/PRAHO",
    "Frihet-io/frihet-mcp",
    "Ub207/vault-sync",
    "SNAPKITTYWEST/vault-fundability-engine",
    "StepFi-app/StepFi-Contracts",
    "mattylll/capiflo-2026-q3-13-business-loans-bad-credit",
    "AIcapital123/gokapital-mca-program-guidelines",
    "ChrisSlat0910/paydex",
    "chrisworkshop/paydex",
    "api-evangelist/ondeck",
    "api-evangelist/credibly",
    "api-evangelist/wholesail",
    "api-evangelist/bluetarp-financial",
    "api-evangelist/aella-credit",
    "api-evangelist/funding-circle",
    "api-evangelist/kaaj",
    "api-evangelist/xepin",
    "api-evangelist/shriram-city",
    "api-evangelist/sba",
]

FREE_MAIL = {"gmail.com", "proton.me", "protonmail.com", "outlook.com", "yahoo.com",
             "hotmail.com", "icloud.com", "fastmail.com", "hey.com", "pm.me",
             "gmx.com", "gmx.de", "web.de", "aol.com", "zoho.com", "mail.com",
             "tutanota.com", "tutamail.com", "mailbox.org", "posteo.net",
             "startmail.com", "riseup.net", "mailfence.com", "skiff.com",
             "runbox.com", "migadu.com", "mxroute.com", "privateemail.com"}

BARE_ROLE = {"code", "commits", "forums", "issues", "github", "git", "build", "ci",
             "dev", "test", "user", "admin", "system", "service",
             "support", "info", "contact", "hello", "team", "office",
             "mail", "postmaster", "webmaster", "hostmaster", "abuse", "privacy",
             "notifications", "marketing", "news", "press"}

JUNK_DOMAIN_PREFIX = {"amazon", "google", "microsoft", "apple", "meta", "netflix",
                      "ibm", "oracle", "intel", "nvidia", "amd", "adyen",
                      "stanford", "edu", "gov", "mil", "corp", "internal"}

UNI_HOSTS = {"utoronto.ca", "uni-muenster.de", "uudoon.in", "uni-ulm.de",
             "uni-freiburg.de", "uni-tuebingen.de", "uni-hamburg.de",
             "uni-bonn.de", "uni-koeln.de", "rwth-aachen.de"}

BOT_LOCAL_SUFFIX = ("+ci", "+bot", "+build", "+deploy", "+release", "+robot",
                    "+automation", "+ops", "+actions")

BARE_EMAIL_LOCAL = {"ci", "cd", "ops", "dev", "build", "deploy", "release",
                    "staging", "qa", "git", "github", "code", "commits",
                    "forums", "issues", "bot", "agent", "automation", "auto",
                    "admin", "test", "user", "noreply", "no-reply",
                    "scripty", "nightly", "jenkins", "buildbot", "l10n",
                    "weblate", "wablate", "hwlate", "localizer", "transbot"}

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot", "auto", "ci"}
JUNK_EXTRA = {"deluxe", "retronica", "stooner", "jpdroid", "mesmo",
              "nightly", "jenkins", "buildbot", "l10n", "scripty",
              "weblate", "localizer", "transbot", "daemon", "horseshoe"}

def is_bot_email(email):
    local = email.split('@')[0].lower()
    domain = email.split('@')[1].lower()
    base = local.split('+')[0]
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    if 'weblate' in local or 'transbot' in local or 'localizer' in local:
        return True
    if 'weblate' in domain or 'transifex' in domain or 'crowdin' in domain:
        return True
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

def is_corporate_email(email):
    d = email.split('@')[1].lower()
    root = d.split('.')[0]
    if root in JUNK_DOMAIN_PREFIX:
        return True
    return False

def first_name_vowel_ok(first):
    fl = first.lower()
    if len(fl) >= 3 and not any(c in 'aeiou' for c in fl):
        return False
    return True

def split_name(raw_name):
    raw = raw_name.strip()
    low = raw.lower()
    if any(t in low for t in BOT_TOKENS):
        return None
    raw = re.sub(r'\([^)]*\)', '', raw)
    raw = re.sub(r'<[^>]*>', '', raw).strip()
    words = [w for w in re.split(r' +', raw) if w.isalpha()]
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

def founder_grade(first, last, email):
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
    if last_l and len(last_l) >= 3 and last_l in domain_l:
        return 1
    return 0

def founder_grade_git_author(first, last, email):
    """Relaxed grade for names from git author."""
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
        if last_l and len(last_l) >= 3 and last_l in local_l:
            return 2
        if first_l and len(first_l) >= 3 and first_l in local_l:
            return 2
        return 2
    if not is_corporate_email(email):
        return 1
    return 0

def clone_one(repo, workdir):
    name = repo.replace("/", "__")
    dest = os.path.join(workdir, name)
    url = f"https://github.com/{repo}.git"
    if os.path.isdir(os.path.join(dest, ".git")):
        pass
    else:
        try:
            r = subprocess.run(["git", "clone", "--quiet", "--filter=blob:none",
                                "--no-checkout", url, dest],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return repo, "CLONE_TIMEOUT", []
        if r.returncode != 0:
            err = r.stderr.strip()[:120]
            if "could not read Username" in err:
                err = "REPO_GONE"
            return repo, f"CLONE_FAIL: {err}", []
    try:
        log = subprocess.run(["git", "-C", dest, "log", "--all",
                              "--format=%an <%ae>"],
                             capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return repo, "LOG_TIMEOUT", []
    return repo, f"ok ({len(log.stdout.splitlines())})", log.stdout.splitlines()

def main():
    workdir = "/tmp/fresh_bizcredit_v4"
    os.makedirs(workdir, exist_ok=True)
    seen = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(clone_one, repo, workdir): repo for repo in BANK}
        for fut in as_completed(futs):
            repo, status, lines = fut.result()
            print(f"[*] {repo}: {status}", flush=True)
            for line in lines:
                if '<' not in line or '>' not in line:
                    continue
                idx = line.rfind('<')
                raw_name = line[:idx].strip()
                email_full = line[idx+1:]
                if '>' not in email_full:
                    continue
                email = email_full[:email_full.index('>')].strip().lower()
                if not email or not valid_email(email):
                    continue
                if is_bot_email(email):
                    continue
                if is_university_email(email):
                    continue
                if is_corporate_email(email):
                    continue
                if email not in seen:
                    seen[email] = raw_name
                elif not seen[email].strip():
                    seen[email] = raw_name

    print(f"[*] total unique valid emails: {len(seen)}", flush=True)

    candidates = []
    for email, raw_name in seen.items():
        name = name_from_email_local(email)
        name_source = "email"
        if not name:
            name = split_name(raw_name)
            name_source = "git_author"
        if not name:
            continue
        first, last = name
        if first.lower() in BARE_ROLE or last.lower() in BARE_ROLE:
            continue
        if not first_name_vowel_ok(first):
            continue
        if name_source == "email":
            grade = founder_grade(first, last, email)
        else:
            grade = founder_grade_git_author(first, last, email)
        if grade >= 1:
            candidates.append((grade, first, last, email, raw_name, name_source))

    import time
    candidates.sort(key=lambda x: (-x[0], x[3]))
    print(f"[*] founder-grade candidates (grade>=1): {len(candidates)}", flush=True)

    MAX_INSERT = 15
    inserted, skipped = 0, 0
    results = []
    for grade, first, last, email, raw_name, name_source in candidates:
        if inserted >= MAX_INSERT:
            break
        pid, status = insert(first, last, email, 'github-repo-fresh')
        if pid:
            inserted += 1
            results.append((pid, grade, first, last, email))
            print(f"  + [{grade}] {first} {last} <{email}> id={pid} (raw: {raw_name}, src: {name_source})", flush=True)
        else:
            skipped += 1
        time.sleep(0.02)

    print(f"\n==== RESULT ====")
    print(f"Inserted: {inserted} | Skipped(exists/err): {skipped}")
    for pid, grade, first, last, email in results:
        print(f"  {pid}\t[{grade}]\t{first} {last}\t{email}")

if __name__ == "__main__":
    main()
