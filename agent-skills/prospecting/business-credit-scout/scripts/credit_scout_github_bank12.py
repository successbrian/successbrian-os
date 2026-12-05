#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #12.

Rotates off bank #11 (doc-mgmt / team-wiki / note-PKM / PM / no-code /
event-ticketing / delivery-coop / healthcare / insurance / fitness / marketing /
photography). Bank #12 niches (SMB-owner / entrepreneur-heavy, all UNMINED):

  * Personal/small-biz finance  — moneymanagerex, kmymoney, homebank
  * Real estate / rental         — OpenEstate, Jomres, solidres
  * Workflow automation (agencies/SMB) — n8n, activepieces, windmill
  * Survey / market research     — LimeSurvey
  * Helpdesk (MSPs/SMB IT)       — faveo-helpdesk, uvdesk
  * Forum / community owners     — flarum, nodebb
  * SMB ERP forks                — flectra, xtuple
  * Ecommerce (fresh region)     — EC-CUBE
  * Email marketing (SMB/agencies) — acymailing
  * Network infra (MSPs/DC)      — netbox
  * E-portfolio/LMS (coaches)    — Mahara
  * CMS (agencies/freelancers)   — wagtail, TYPO3, grav, concretecms

Hardening over bank #11:
  * bare-role EMAIL-local check (ci@ / cd@ / ops@ / build@ ...) — bank #11 lesson
    (ci@photoprism.app slipped via fake git-author name "Cathie Integra").
  * JUNK_EXTRA surnames from bank #11 rejected records (deluxe, retronica, ...).
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

BANK = [
    # Personal / small-business finance (owners, bookkeepers, solopreneurs)
    "moneymanagerex/moneymanagerex",
    "KDE/kmymoney",
    "MaximeCaron/homebank",
    # Real estate / rental / property (brokers, landlords, hoteliers)
    "OpenEstate/OpenEstate-ImmoTool",
    "jomres/Jomres",
    "solidres/solidres",
    # Workflow automation / low-code (agencies, SMB ops)
    "n8n-io/n8n",
    "activepieces/activepieces",
    "windmill-labs/windmill",
    # Survey / market research (researchers, agencies)
    "LimeSurvey/LimeSurvey",
    # Helpdesk / support (MSPs, SMB IT providers)
    "ladybirdweb/faveo-helpdesk",
    "uvdesk/community-skeleton",
    # Forum / community (community owners, niche publishers)
    "flarum/flarum",
    "nodebb/nodebb",
    # SMB ERP forks (odoo/xTuple forks)
    "flectra-hq/flectra",
    "xtuple/xtuple",
    # Ecommerce (fresh region — Japanese SMB ecommerce)
    "EC-CUBE/ec-cube",
    # Email marketing (SMB / agencies)
    "acyba/acymailing",
    # Network infra / DCIM (MSPs, datacenter operators, freelance netadmins)
    "netbox-community/netbox",
    # E-portfolio / LMS (coaches, trainers, instructors)
    "MaharaProject/mahara",
    # CMS (agencies, freelancers)
    "wagtail/wagtail",
    "TYPO3/typo3",
    "getgrav/grav",
    "concretecms/concretecms",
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
# Bare role-words as the ENTIRE email local part (before '+') — bank #11 lesson:
# ci@photoprism.app slipped via fake git-author name "Cathie Integra".
BARE_EMAIL_LOCAL = {"ci", "cd", "ops", "dev", "build", "deploy", "release",
                    "staging", "qa", "git", "github", "code", "commits",
                    "forums", "issues", "bot", "agent", "automation", "auto",
                    "admin", "test", "user", "noreply", "no-reply"}
# Surname junk surfaced by bank #11 rejected records
JUNK_EXTRA = {"deluxe", "retronica", "stooner", "jpdroid", "mesmo"}


def is_bot_email(email):
    local = email.split('@')[0].lower()
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    base = local.split('+')[0]
    if base in BARE_EMAIL_LOCAL:
        return True
    return False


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
    workdir = "/tmp/bizcredit_repos12"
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
