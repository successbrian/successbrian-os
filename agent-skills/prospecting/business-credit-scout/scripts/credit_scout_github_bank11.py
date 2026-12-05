#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #11.

Rotates off bank #10 (web-analytics / email-marketing / booking / fleet /
marketplace / community / CMS / file-sync / LMS / wiki / team-chat / CRM).
Bank #11 niches (SMB-owner / independent-consultant heavy, all UNMINED):

  * Document management        — paperless-ngx (SMB ops, bookkeepers)
  * Team knowledge / wiki      — outline, dokuwiki, xwiki (SMB intranet)
  * Note / PKM (consultants)   — logseq, joplin, siyuan, AppFlowy, AFFiNE
  * Project management         — makeplane/plane, focalboard, hcengineering (Huly)
  * No-code platform           — nocobase (agencies/SMB)
  * Event ticketing            — pretix, attendize (event organizers)
  * Delivery co-op             — CoopCycle (courier/logistics co-ops)
  * Healthcare practice        — frappe/health (clinics)
  * Insurance                  — openimis (insurance brokers/TPAs)
  * Fitness / gym              — wger (gym owners)
  * Marketing / link shortener — shlink (marketing agencies)
  * Photography                — photoprism (pro photographers)
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

BANK = [
    # Document management (SMB ops, bookkeepers, law firms)
    "paperless-ngx/paperless-ngx",
    # Team knowledge / wiki (SMB intranet, consultancies)
    "outline/outline",
    "dokuwiki/dokuwiki",
    "xwiki/xwiki-platform",
    # Note / PKM (consultants, founders, knowledge workers)
    "logseq/logseq",
    "laurent22/joplin",
    "siyuan-note/siyuan",
    "AppFlowy-IO/AppFlowy",
    "toeverything/AFFiNE",
    # Project management (startups, SMB, agencies)
    "makeplane/plane",
    "mattermost/focalboard",
    "hcengineering/platform",
    # No-code platform (agencies building client apps = SMB consultants)
    "nocobase/nocobase",
    # Event ticketing (event organizers, venues = entrepreneurs)
    "pretix/pretix",
    "attendize/attendize",
    # Delivery / logistics co-op (courier, last-mile SMB co-ops)
    "CoopCycle/coopcycle",
    # Healthcare practice management (clinics)
    "frappe/health",
    # Insurance (brokers, TPAs, microinsurers)
    "openimis/openimis-be_py",
    # Fitness / gym management (gym owners)
    "wger-project/wger",
    # Marketing / link shortener (marketing agencies)
    "shlinkio/shlink",
    # Photography (pro photographers = sole props)
    "photoprism/photoprism",
]

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot", "weblate", "crowdin", "transifex",
              "dependabot-preview", "azure-pipelines", "travis-ci", "circleci")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot", "auto", "ci"}
# Email local-part suffixes that signal a CI/ops bot account (bank #8 lesson)
BOT_LOCAL_SUFFIX = ("+ci", "+bot", "+build", "+deploy", "+release", "+robot",
                    "+automation", "+ops", "+actions")
# Bare role-alias words that slipped as names in bank #9 (code.commits@, forums@)
BARE_ROLE = {"code", "commits", "forums", "issues", "github", "git", "build", "ci"}


def is_bot_email(email):
    local = email.split('@')[0].lower()
    return any(local.endswith(s) for s in BOT_LOCAL_SUFFIX)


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
                       capture_output=True, text=True, timeout=280)
    if r.returncode != 0:
        err = r.stderr.strip()[:120]
        if "could not read Username" in err:
            err = "REPO_GONE (auth prompt)"
        return repo, f"CLONE_FAIL: {err}", []
    log = subprocess.run(["git", "-C", dest, "log", "--all",
                          "--format=%an <%ae>"], capture_output=True,
                         text=True, timeout=120)
    lines = log.stdout.splitlines()
    return repo, f"ok ({len(lines)} author lines)", lines


def main():
    workdir = "/tmp/bizcredit_repos11"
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
        if first.lower() in BARE_ROLE or last.lower() in BARE_ROLE:
            skipped += 1
            continue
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
