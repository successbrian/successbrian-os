#!/usr/bin/env python3
"""
Business Credit Scout - Targeted HN comment search for entrepreneurs with direct emails
Run: python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/business-credit-scout/scripts/credit_scout_hn.py

Key phrases that actually yield emails (Sep 2026):
  "email me at"  → most productive
  "reach me at"
  "contact me at"
  "drop me an email"
  "shoot me an email"
  "my email is" "gmail"

Longer phrases (full sentences) return 0 results even when valid comments exist.
Short keyword-style queries outperform full-text phrase matching on HN Algolia.
"""
import json
import re
import subprocess
import time
import requests
from datetime import datetime, timedelta

HN_API = "https://hn.algolia.com/api/v1/search"
GH_API = "https://api.github.com/users/"

CUTOFF_TS = int((datetime.now() - timedelta(days=30)).timestamp())

EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')

SKIP_DOMAINS = {
    'github.com', 'google.com', 'microsoft.com', 'apple.com', 'amazon.com',
    'meta.com', 'netflix.com', 'uber.com', 'linkedin.com', 'twitter.com',
    'ycombinator.com', 'stanford.edu', 'harvard.edu', 'mit.edu', 'icloud.com',
    'aol.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'live.com', 'msn.com'
}

BAD_LOCAL = {'founders', 'team', 'jobs', 'careers', 'hr', 'info', 'support', 'admin', 'press', 'hello', 'contact', 'noreply', 'notify'}

def extract_emails(text):
    if not text:
        return []
    return [m.group(0).lower() for m in EMAIL_RE.finditer(text)]

def is_good_email(email):
    if not email or '@' not in email:
        return False
    try:
        lp, dom = email.lower().split('@', 1)
    except:
        return False
    if dom in SKIP_DOMAINS:
        return False
    if lp in BAD_LOCAL:
        return False
    if lp.startswith(('+', '-')):
        return False
    if len(dom.split('.')[0]) < 2:
        return False
    return True

def parse_name_from_email(email):
    lp = email.split('@')[0]
    for sep in ('.', '_', '-'):
        if sep in lp:
            parts = [p for p in lp.split(sep) if p]
            if len(parts) >= 2:
                first, last = parts[0], parts[-1]
                if (len(first) >= 2 and len(last) >= 2 and
                    not first.isdigit() and not last.isdigit()):
                    return f"{first.capitalize()} {last.capitalize()}"
    return None

def resolve_github_name(username):
    if not username:
        return None
    try:
        r = requests.get(GH_API + username,
                        headers={'User-Agent': 'SuccessBrianOS/1.0'},
                        timeout=10)
        if r.status_code == 200:
            data = r.json()
            name = data.get('name', '').strip()
            if name and len(name) >= 3 and not any(c.isdigit() for c in name):
                return name
    except:
        pass
    return None

def email_exists(email):
    """Check if email already in DB — uses indexed lookup, never preloads."""
    sql = f"SELECT 1 FROM people.emails WHERE lower(email)=lower('{email}');"
    cmd = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
           '-d', 'people_unified', '-t', '-A', '-q', '-c', sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    return result.returncode == 0 and result.stdout.strip() == '1'

def insert_person(first, last, email):
    esc = lambda s: (s or '').replace("'", "''")
    f, l, e = esc(first), esc(last), esc(email)

    person_sql = f"""INSERT INTO people.people
                     (first_name, last_name, source, tags, status)
                     VALUES ('{f}', '{l}', 'credit-scout',
                             ARRAY['business_credit','entrepreneur'], 'new')
                     RETURNING id;"""

    cmd = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
           '-d', 'people_unified', '-t', '-A', '-q', '-c', person_sql]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if result.returncode != 0 or not result.stdout.strip():
        return None

    person_id = result.stdout.strip().split()[0]

    email_sql = f"""INSERT INTO people.emails
                    (person_id, email, source)
                    VALUES ({person_id}, '{e}', 'credit-scout')
                    ON CONFLICT DO NOTHING;"""

    cmd = ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
           '-d', 'people_unified', '-t', '-A', '-q', '-c', email_sql]

    subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    return person_id

# Working phrase list (Sep 2026)
PHRASES = [
    '"email me at"',
    '"reach me at"',
    '"contact me at"',
    '"my email is" "gmail"',
    '"drop me an email"',
    '"shoot me an email"',
]

def main():
    print(f"Business Credit Scout - {datetime.now().isoformat()}")
    print(f"Cutoff: {CUTOFF_TS}")

    prospects = []
    seen_emails = set()

    for phrase in PHRASES:
        print(f"\nSearching: {phrase}")
        try:
            params = {
                'query': phrase,
                'tags': 'comment',
                'hitsPerPage': 50,
                'numericFilters': f'created_at_i>{CUTOFF_TS}'
            }
            r = requests.get(HN_API, params=params, timeout=15)
            if r.status_code != 200:
                print(f"  HN API error: {r.status_code}")
                continue

            data = r.json()
            hits = data.get('hits', [])
            print(f"  Found {len(hits)} comments")

            for hit in hits:
                author = hit.get('author', '')
                comment_text = hit.get('comment_text', '')

                if not comment_text:
                    continue

                emails = extract_emails(comment_text)
                for email in emails:
                    if email in seen_emails:
                        continue
                    if not is_good_email(email):
                        continue

                    seen_emails.add(email)

                    full_name = None

                    if author:
                        gh_name = resolve_github_name(author)
                        if gh_name:
                            full_name = gh_name
                            time.sleep(0.5)

                    if not full_name:
                        full_name = parse_name_from_email(email)

                    if not full_name:
                        continue

                    parts = full_name.strip().split()
                    if len(parts) < 2:
                        continue
                    first_name = parts[0].capitalize()
                    last_name = ' '.join(p.capitalize() for p in parts[1:])

                    if last_name.lower() in ('founder', 'owner', 'user', 'test', 'dev', 'code'):
                        continue

                    if email_exists(email):
                        print(f"  ~ Already exists: {email}")
                        continue

                    prospects.append((first_name, last_name, email, author))
                    print(f"  + {first_name} {last_name} <{email}> via {author}")

                    if len(prospects) >= 10:
                        break

            if len(prospects) >= 10:
                break

        except Exception as e:
            print(f"  Error: {e}")
            continue

    print(f"\n{'='*50}")
    print(f"Found {len(prospects)} prospects")

    inserted = 0
    for first, last, email, source in prospects:
        print(f"Inserting: {first} {last} <{email}>")
        pid = insert_person(first, last, email)
        if pid:
            print(f"  ✓ id={pid}")
            inserted += 1
        else:
            print(f"  ✗ failed")
        time.sleep(0.5)

    print(f"\nInserted: {inserted}/{len(prospects)}")
    return inserted

if __name__ == '__main__':
    main()
