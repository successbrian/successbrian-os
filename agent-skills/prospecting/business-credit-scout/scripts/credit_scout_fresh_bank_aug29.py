#!/usr/bin/env python3
"""
Fresh GitHub bank — Aug 29 cron.
Mines NEW unmined repos (not in any prior bank) targeting SMB business-owner
verticals: invoicing, CRM, ERP, WMS/inventory, BPM, property-mgmt, POS.
Reuses credit_scout_v3 insert() + credit_scout_followup_harvest filters.
"""
import os, re, sys, glob, subprocess, time, requests

SKILL_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SKILL_DIR)
from credit_scout_v3 import (pg, valid_email, valid_person_name, name_from_email_local, insert, load_existing)
from credit_scout_followup_harvest import (is_bot_email, is_university_email,
    founder_grade, split_name, company_first_guard, surname_in_email,
    first_name_vowel_ok, discover as _discover)

# --- Verify repos are truly unmined before running ---
MINED = set()
for f in glob.glob(os.path.join(SKILL_DIR, "credit_scout_github_bank*.py")):
    txt = open(f).read()
    m = re.search(r'BANK\s*=\s*\[(.*?)\]', txt, re.DOTALL)
    if m:
        for r in re.findall(r'"([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)"', m.group(1)):
            MINED.add(r)

# Fresh repos (verified NEW via GitHub search API, business-owner verticals)
BANK = [
    # Invoicing / billing — business owners invoicing clients
    "crater-invoice-inc/crater",          # 8340★ open source invoicing
    "InvoiceShelf/InvoiceShelf",          # 1810★ open source invoicing
    "piratuks/invoice-builder",            # 968★ invoice builder
    "namespace-ee/upcount",               # 394★ invoicing for freelancers
    # CRM — customer relationship, often owner-run
    "luckyshot/CRMx",                     # 110★ micro-CRM freelancers
    "HybirdCorp/creme_crm",               # 68★ configurable open-source CRM
    # ERP / business mgmt
    "open-mercato/open-mercato",           # 1690★ CRM/ERP commerce foundation
    "TheWebFosters/project-camp",          # 274★ project mgmt + CRM + invoicing
    "DoliCloud/SellYourSaas",             # 291★ SaaS selling platform
    "krishkhinchi/Odoo_Clone",            # 78★ Odoo clone (business suite)
    # WMS / inventory — business operators
    "fjykTec/ModernWMS",                  # 1688★ warehouse management
    "Part-DB/Part-DB-server",             # 1739★ inventory management (electronics)
    "stemword/php-inventory-management-system",  # 292★ inventory + invoicing
    "open-condo-software/condo",          # 402★ property management SaaS
]

MAX_INSERT = 15

def git_clone(url, dest):
    """Clone with full-history, no blobs (cheap), reuse if cached."""
    if os.path.isdir(os.path.join(dest, ".git")):
        print(f"  [cache] {dest}")
        return True
    cmd = ["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", url, dest]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return os.path.isdir(os.path.join(dest, ".git"))
    except subprocess.TimeoutExpired:
        return False
    return False

def main():
    # Verify all repos are new
    truly_new = [r for r in BANK if r not in MINED]
    already_mined = [r for r in BANK if r in MINED]
    if already_mined:
        print(f"[!] WARNING — already mined, skipping: {already_mined}")
    if not truly_new:
        print("[!] No new repos to mine — all are already in prior banks")
        return
    print(f"[*] {len(truly_new)} fresh repos to clone: {truly_new}")

    existing = load_existing()
    seen = {}
    base = "/tmp/bizcredit_repos_fresh"
    os.makedirs(base, exist_ok=True)

    for repo in truly_new:
        dest = os.path.join(base, repo.replace("/", "__"))
        url = f"https://github.com/{repo}.git"
        ok = git_clone(url, dest)
        if not ok:
            print(f"  [fail] {repo} — clone failed/missing"
                  , flush=True)
            continue
        # git log
        try:
            log = subprocess.run(
                ["git", "-C", dest, "log", "--all", "--format=%an <%ae>"],
                capture_output=True, text=True, encoding='utf-8',
                errors='replace', timeout=300)
        except subprocess.TimeoutExpired:
            continue
        for line in log.stdout.splitlines():
            m = re.match(r'^(.*?)\s*<([^>]+)>$', line)
            if not m:
                continue
            raw_name, email = m.group(1), m.group(2).strip().lower()
            if not valid_email(email) or is_bot_email(email) or is_university_email(email):
                continue
            if not seen or email not in seen:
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
        if first.lower() in ('code','commits','forums','issues','github','git','build','ci') or \
           last.lower() in ('code','commits','forums','issues','github','git','build','ci'):
            continue
        if not first_name_vowel_ok(first):
            continue
        grade = founder_grade(first, last, email)
        if grade >= 2:
            candidates.append((grade, first, last, email, raw_name))

    candidates.sort(key=lambda x: (-x[0], x[3]))
    print(f"[*] founder-grade candidates (grade>=2): {len(candidates)}", flush=True)

    inserted = 0
    skipped = 0
    results = []
    for grade, first, last, email, raw_name in candidates:
        if inserted >= MAX_INSERT:
            break
        pid, status = insert(first, last, email, 'github-fresh-bank')
        if pid:
            inserted += 1
            results.append((pid, grade, first, last, email))
            print(f"  + [{grade}] {first} {last} <{email}> id={pid} (was: {raw_name})", flush=True)
        else:
            skipped += 1

    print(f"\n==== RESULT ====\nInserted: {inserted} | Skipped(exists/err): {skipped}", flush=True)
    for pid, grade, first, last, email in results:
        print(f"  {pid}\t[{grade}]\t{first} {last}\t{email}", flush=True)

if __name__ == '__main__':
    main()
