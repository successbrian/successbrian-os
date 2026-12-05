#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #13.

Rotates off bank #12 (personal/small-biz finance / real-estate / workflow-automation
/ survey / helpdesk-MSP / forum / SMB-ERP / ecommerce / email-marketing / net-infra /
e-portfolio / CMS). Bank #13 theme: **Main Street + local-service SMBs + fresh SaaS**
— restaurant POS, helpdesk (MSP/SMB IT), SMB accounting, personal/small-biz finance,
grocery ERP, modern CRM, inventory, HR, headless commerce, scheduling/booking, church
mgmt, nonprofit CRM, community Q&A, survey, personal CRM, automation. All mid-size
niche repos (NOT top-100 mega-repos — those return depth-capped 120 lines of mostly
already-in-DB committers per bank #12 lesson).

Hardening over bank #12:
  * depth=300 (bank #12 used 120; mid-size repos yield more committers at 300).
  * FIRST_NAME_VOWEL gate: reject consonant-only 3+ char first names (bank #12's
    "Tky Saitama" leak — the consonant-only gate only checked surnames).
  * JUNK_EXTRA adds automation-account local parts: nightly, jenkins, buildbot, l10n
    (bank #12: "Daemon Script" <scripty@kde.org> KDE bot slipped past BARE_EMAIL_LOCAL).
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

BANK = [
    # Restaurant / food-service POS (owners, franchisees, independent restaurateurs)
    "opensourcepos/opensourcepos",
    # Helpdesk / ticketing (MSPs, SMB IT providers, IT consultants)
    "osTicket/osTicket",
    "zammad/zammad",
    "freescout-helpdesk/freescout",
    # SMB accounting / bookkeeping (owners, bookkeepers, solopreneurs)
    "akaunting/akaunting",
    "frappe/books",
    "gnucash/gnucash",
    # Personal / small-business finance
    "firefly-iii/firefly-iii",
    # Home / small-org ERP & inventory
    "grocy/grocy",
    "partkeepr/PartKeepr",
    # Modern / SMB CRM (fresh — twenty + krayin are newer, not in earlier banks)
    "twentyhq/twenty",
    "krayin/laravel-crm",
    # HR / people ops (staffing, PEO-adjacent, SMB HR)
    "frappe/hrms",
    # Headless commerce / e-commerce platforms
    "shuup/shuup",
    "vendure-ecommerce/vendure",
    "medusajs/medusa",
    # Scheduling / booking (agencies, salons, consultants, service providers)
    "calcom/cal.com",
    # Church / nonprofit / membership management
    "ChurchCRM/CRM",
    # Community / Q&A platforms (niche publishers, community owners)
    "answerdev/answer",
    # Survey / forms (agencies, researchers)
    "formbricks/formbricks",
    # Automation / self-hosted agents (agencies, ops consultants)
    "huginn/huginn",
]

BOT_TOKENS = ("[bot]", "dependabot", "renovate", "github-actions", "actions-user",
              "web-flow", "codesee", "imgbot", "allcontributors", "greenkeeper",
              "fossabot", "sonarcloud", "codecov", "semantic-release", "snyk-bot",
              "mifosbot", "tryton-bot", "weblate", "crowdin", "transifex",
              "dependabot-preview", "azure-pipelines", "travis-ci", "circleci")
BARE_BOT = {"bot", "agent", "cursor", "automation", "copilot", "auto", "ci"}
BOT_LOCAL_SUFFIX = ("+ci", "+bot", "+build", "+deploy", "+release", "+robot",
                    "+automation", "+ops", "+actions")
BARE_ROLE = {"code", "commits", "forums", "issues", "github", "git", "build", "ci"}
BARE_EMAIL_LOCAL = {"ci", "cd", "ops", "dev", "build", "deploy", "release",
                    "staging", "qa", "git", "github", "code", "commits",
                    "forums", "issues", "bot", "agent", "automation", "auto",
                    "admin", "test", "user", "noreply", "no-reply",
                    "scripty", "nightly", "jenkins", "buildbot", "l10n"}
# Surname junk surfaced by bank #11 + #12 rejected records + automation accounts
JUNK_EXTRA = {"deluxe", "retronica", "stooner", "jpdroid", "mesmo",
              "nightly", "jenkins", "buildbot", "l10n", "scripty"}


def is_bot_email(email):
    local = email.split('@')[0].lower()
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    base = local.split('+')[0]
    if base in BARE_EMAIL_LOCAL:
        return True
    return False


def first_name_vowel_ok(first):
    """Reject consonant-only 3+ char first names (bank #12 'Tky Saitama' leak).

    Counts aeiou ONLY (NOT 'y') — bank #13's own verification caught that
    counting 'y' as a vowel lets initialisms like 'Tky'/'Ytx' pass. Pure-'y'
    first names (Lynn/Brynn/Gwyn) are rare enough to trade away vs. the
    consonant-cluster garbage they'd otherwise admit.
    """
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


def clone_one(repo, workdir, depth=300):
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
    workdir = "/tmp/bizcredit_repos13"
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
        if first.lower() in JUNK_EXTRA or last.lower() in JUNK_EXTRA:
            skipped += 1
            continue
        if not first_name_vowel_ok(first):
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
