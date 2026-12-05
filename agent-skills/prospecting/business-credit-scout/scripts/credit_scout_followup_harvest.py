#!/usr/bin/env python3
"""Business Credit Scout — cache-driven follow-up harvest (reusable).

Re-runs the founder-grade pipeline against ALREADY-CLONED repos (zero re-clone
cost), harvesting the tail left un-inserted by earlier banks' MAX_INSERT caps.

Auto-discovers cached clones: each dir is /tmp/bizcredit_reposNN/<owner>__<repo>
→ owner/repo (dir name uses '__' because '/' can't be a dirname). Reuses the v3
filters + the bank46 hardened chain + founder_grade gate (grade>=2). Iterates the
FULL sorted candidate list and breaks only after the net-new cap — insert()'s
email-dedup skips the already-inserted top-N, so never slice candidates[:MAX].

Usage:
  python3 credit_scout_followup_harvest.py [MAX_INSERT] [cache_glob ...]

  MAX_INSERT   default 10
  cache_glob   default '/tmp/bizcredit_repos*'  (extra globs are appended)

Example (combined harvest across banks #45/#48/#49 in one pass):
  python3 credit_scout_followup_harvest.py 10 '/tmp/bizcredit_repos4*'

The clone dirs persist across runs; delete /tmp/bizcredit_reposNN only when the
repo is retired. This is the cheapest cycle available while caches persist.
"""
import os, re, sys, glob, subprocess

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

FREE_MAIL = {"gmail.com", "proton.me", "protonmail.com", "outlook.com", "yahoo.com",
             "hotmail.com", "icloud.com", "fastmail.com", "hey.com", "pm.me", "live.com",
             "gmx.com", "gmx.de", "web.de", "aol.com", "zoho.com", "mail.com", "tutanota.com"}

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot", "weblate", "crowdin", "transifex",
              "dependabot-preview", "azure-pipelines", "travis-ci", "circleci", "transbot")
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
              "bookstore", "dark", "assazi",
              # bank #46 brand words (hosting CP / security / monitoring)
              "froxlor", "vesta", "vestacp", "cloudpanel",
              "securityonion", "security", "thehive", "thehiveproject",
              "misp", "librenms", "cacti", "munin", "smokeping", "oetiker",
              # bank #48/#49 brand words (ERP/ATS/HR/headless-commerce)
              "trytond", "tryton", "opencats", "sentrifugo", "medusa",
              "medusajs", "ajenti", "checkmk", "cockpit", "itop",
              "fogproject", "greenbone", "openvas", "hestiacp", "netdata",
              "portainer", "wazuh", "webmin"}

UNI_HOSTS = {"utoronto.ca", "uni-muenster.de", "uudoon.in", "uni-ulm.de",
             "uni-freiburg.de", "uni-tuebingen.de", "uni-hamburg.de",
             "uni-bonn.de", "uni-koeln.de", "rwth-aachen.de"}


def discover(globs):
    """Map cached clone dirs back to owner/repo. Dir name is owner__repo."""
    repos = []
    for g in globs:
        for d in sorted(glob.glob(g)):
            if not os.path.isdir(d):
                continue
            for sub in sorted(os.listdir(d)):
                full = os.path.join(d, sub)
                if os.path.isdir(os.path.join(full, ".git")):
                    repo = sub.replace("__", "/", 1)
                    repos.append((repo, full))
    return repos


def is_bot_email(email):
    local = email.split('@')[0].lower()
    domain = email.split('@')[1].lower()
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    if 'weblate' in local or 'transbot' in local or 'localizer' in local:
        return True
    if 'weblate' in domain or 'transifex' in domain or 'crowdin' in domain:
        return True
    if local.split('+')[0] in BARE_EMAIL_LOCAL:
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
    return not (len(fl) >= 3 and not any(c in 'aeiou' for c in fl))


def split_name(raw_name):
    raw = raw_name.strip()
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
    return s in email.lower().split('@')[0]


def founder_grade(first, last, email):
    try:
        local, domain = email.split('@')
    except ValueError:
        return 0
    domain_l = domain.lower()
    local_l = local.lower().split('+')[0]
    first_l, last_l = first.lower(), last.lower()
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


def mine_repo(repo, dest):
    """Read committer log directly from an already-cloned dir (no clone step)."""
    if not os.path.isdir(os.path.join(dest, ".git")):
        return repo, "MISSING_CACHE", []
    try:
        log = subprocess.run(["git", "-C", dest, "log", "--all", "--format=%an <%ae>"],
                             capture_output=True, text=True, encoding='utf-8',
                             errors='replace', timeout=300)
    except subprocess.TimeoutExpired:
        return repo, "LOG_TIMEOUT", []
    lines = log.stdout.splitlines()
    return repo, f"ok ({len(lines)} author lines)", lines


def main():
    args = sys.argv[1:]
    max_insert = 10
    globs = ['/tmp/bizcredit_repos*']
    if args:
        if args[0].isdigit():
            max_insert = int(args[0])
            args = args[1:]
        if args:
            globs = args

    BANK = discover(globs)
    print(f"[*] discovered {len(BANK)} cached clones", flush=True)
    for repo, dest in BANK:
        print(f"    {repo}  <-  {dest}", flush=True)

    seen = {}
    for repo, dest in BANK:
        repo, status, lines = mine_repo(repo, dest)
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

    inserted, skipped = 0, 0
    results = []
    for grade, first, last, email, raw_name in candidates:
        if inserted >= max_insert:
            break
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
