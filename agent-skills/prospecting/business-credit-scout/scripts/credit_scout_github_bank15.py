#!/usr/bin/env python3
"""Business Credit Scout — GitHub repo mining, fresh bank #15.

Rotates off bank #14 (practice-mgmt / B2B back-office). Bank #15 theme:
**Main-Street / local-service business owners** — property & rental management
(landlords), hotel/B&B booking, gym & fitness studio owners, private tutoring/
schooling, salon & barbershop owners, auto-repair garages, and laundromats.
Fresh niches not covered by banks #2-#14. Mid-size repos only (no top-100 mega).

Hardening carried over from bank #14: weblate/localizer alias block, foreign-
university domain guard, pseudonym display-name guard, `root@` role block,
`.localdomain`/`.fritz.box` intranet block (all live in credit_scout_v3.py now).
"""
import os, re, sys, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts"
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name,
                             name_from_email_local, insert)

BANK = [
    # Property / rental management (landlords, property managers)
    "microrealestate/microrealestate",
    "aelassas/movinin",
    # Hotel / hospitality booking (hotel & B&B owners)
    "qloapps/qloapps",
    # Gym / fitness studio management (gym & studio owners)
    "wger-project/wger",
    "lubusIN/gymie",
    "johndavedecano/laragym",
    "mayerbalintdev/GYM-One",
    # Private tutoring / schooling (tutoring-center owners, edtech)
    "hassanhabib/OtripleS",
    "t1112000/tutor-management-app",
    # Salon / barbershop / spa (beauty-service owners)
    "SGrappelli/pronto",
    "dalpat98/Barber-Booking-App",
    # Auto repair / garage (garage owners, mechanics)
    "dimitar-grigorov/GarageBuddy",
    "wangonya/auto-repair-saas",
    # Laundry / dry-cleaning (laundromat owners)
    "mohaiminur/laundry",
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
                    "scripty", "nightly", "jenkins", "buildbot", "l10n",
                    "weblate", "wablate", "hwlate", "localizer"}
JUNK_EXTRA = {"deluxe", "retronica", "stooner", "jpdroid", "mesmo",
              "nightly", "jenkins", "buildbot", "l10n", "scripty",
              "weblate", "localizer"}

UNI_HOSTS = {"utoronto.ca", "uni-muenster.de", "uudoon.in", "uni-ulm.de",
             "uni-freiburg.de", "uni-tuebingen.de", "uni-hamburg.de",
             "uni-bonn.de", "uni-koeln.de", "rwth-aachen.de"}


def is_bot_email(email):
    local = email.split('@')[0].lower()
    if any(local.endswith(s) for s in BOT_LOCAL_SUFFIX):
        return True
    if 'weblate' in local:
        return True
    base = local.split('+')[0]
    if base in BARE_EMAIL_LOCAL:
        return True
    return False


def is_university_email(email):
    d = email.split('@')[1].lower()
    if d in UNI_HOSTS:
        return True
    if d.endswith(tuple('.' + h for h in UNI_HOSTS)):
        return True
    first_seg = d.split('.')[0]
    if first_seg.startswith('uni-') or first_seg.startswith('u-'):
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
    workdir = "/tmp/bizcredit_repos15"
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
    inserted, skipped = 0, 0
    results = []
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
