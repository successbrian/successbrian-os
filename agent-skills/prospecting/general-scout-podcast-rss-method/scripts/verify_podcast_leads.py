#!/usr/bin/env python3
"""
Verification script for podcast RSS leads.
Checks that leads inserted today have personal emails and no business names.
"""

import psycopg2
import re

# Connect to DB
conn = psycopg2.connect(host="/var/run/postgresql", dbname="ecosystem_central", user="successbrian")
cur = conn.cursor()

# Fetch leads inserted today (adjust date as needed)
cur.execute("""
    SELECT id, full_name, email, source, source_url
    FROM lead_scraper.oliabo_leads
    WHERE source = 'general-scout:podcast-rss'
      AND created_at >= CURRENT_DATE
    ORDER BY id DESC
""")
rows = cur.fetchall()

print(f"Fetched {len(rows)} leads from DB")
print("="*60)

# Business name regex (same as in script)
BUSINESS_NAME_RE = re.compile(
    r'\b(?:LLC|INC|CORP(?:ORATION)?|LTD|LLP|COMPANY|P\.?C\.?|PLLC|'
    r'PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|'
    r'SERVICES|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|'
    r'MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|'
    r'EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|'
    r'SEMINARY|STOREFRONT|PODCAST|NETWORK|MEDIA|RADIO|CHANNEL)\b|&',
    re.IGNORECASE,
)

# Personal email domains
PERSONAL_DOMAINS = {
    "gmail.com", "yahoo.com", "outlook.com", "me.com", "icloud.com",
    "aol.com", "hotmail.com", "msn.com", "live.com", "comcast.net",
    "protonmail.com", "proton.me", "gmx.com", "zoho.com",
    "earthlink.net", "verizon.net", "att.net", "sbcglobal.net",
    "charter.net", "cox.net", "bigpond.net", "optusnet.com.au",
    "shaw.ca", "rogers.com", "telus.net", "bell.net",
    "googlemail.com", "mac.com"
}

def is_business_name(name):
    if not name:
        return False
    if not re.search(r'\s', name) and ('_' in name or re.search(r'\d', name)):
        return True
    if BUSINESS_NAME_RE.search(name):
        return True
    if re.search(r'\bCO\b\.?', name, re.IGNORECASE):
        return True
    if len(name.strip()) <= 2 and not re.search(r'\s', name):
        return True
    return False

def is_personal_email(email):
    email = email.lower().strip().rstrip('.').rstrip(',')
    if '@' not in email:
        return False
    local, _, domain = email.partition('@')
    skip = {"info", "admin", "support", "contact", "sales", "noreply",
            "no-reply", "press", "hello", "team", "hq", "office",
            "postmaster", "webmaster", "host", "podcast", "editor",
            "editors", "producer", "booking"}
    if local.split('.')[0] in skip or local in skip:
        return False
    return domain in PERSONAL_DOMAINS

# Check each lead
bad = []
for i, (id_val, full_name, email, source, source_url) in enumerate(rows, start=1):
    print(f"{i:2d}. ID: {id_val}")
    print(f"    Name: {full_name}")
    print(f"    Email: {email}")
    print(f"    Source: {source}")
    print(f"    URL: {source_url}")
    
    issues = []
    if is_business_name(full_name):
        issues.append("FLAGGED AS BUSINESS NAME")
    if not is_personal_email(email):
        issues.append("NOT A PERSONAL EMAIL")
    if source != 'general-scout:podcast-rss':
        issues.append("WRONG SOURCE")
    
    if issues:
        print(f"    *** ISSUES: {', '.join(issues)} ***")
        bad.append((id_val, issues))
    else:
        print("    OK")
    print()

print("="*60)
print(f"Total leads checked: {len(rows)}")
print(f"Leads with issues: {len(bad)}")
if bad:
    print("Bad leads:")
    for id_val, issues in bad:
        print(f"  ID {id_val}: {issues}")

# Also check for duplicates in the set we just fetched
emails = [email for _, _, email, _, _ in rows]
names = [full_name for _, full_name, _, _, _ in rows]
dup_emails = set([e for e in emails if emails.count(e) > 1])
dup_names = set([n for n in names if names.count(n) > 1])
if dup_emails:
    print(f"Duplicate emails in batch: {dup_emails}")
if dup_names:
    print(f"Duplicate names in batch: {dup_names}")

cur.close()
conn.close()