#!/usr/bin/env python3
"""AI Scout batch insert — write all INSERTs to one SQL file, execute with psql -f.

WHY: psql -c opens a new session each time. currval('people.people_id_seq')
fails across sessions. psql -f keeps one session so currval() sees the
immediately preceding nextval().

Usage: python3 ai_scout_batch.py < leads_raw.txt > batch.sql
Then: psql -h /var/run/postgresql -U successbrian -d people_unified -f batch.sql
"""
import sys, re

def main():
    people_inserts = []
    email_inserts = []
    seen_emails = set()

    for line in sys.stdin:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        # Expected: FirstName LastName|email|repo
        parts = line.split('|')
        if len(parts) < 2:
            continue
        name, email = parts[0], parts[1]
        repo = parts[2] if len(parts) > 2 else 'unknown'

        # Skip no-reply/github proxy emails
        if any(x in email.lower() for x in ['noreply', 'github.com', 'users.noreply']):
            continue
        # Require first + last name
        if not re.search(r'\S+\s+\S+', name):
            continue
        # Dedup by email
        if email in seen_emails:
            continue
        seen_emails.add(email)

        first, last = name.split(' ', 1)
        people_inserts.append(
            f"INSERT INTO people.people (first_name, last_name, source, tags, status) "
            f"VALUES ('{first}', '{last}', 'ai-scout', ARRAY['ai'], 'new');"
        )
        # placeholder for person_id — will be replaced after people insert
        email_inserts.append(
            f"-- EMAIL:{email}|{repo}"
        )

    with open('/tmp/ai_scout_batch.sql', 'w') as f:
        for p in people_inserts:
            f.write(p + '\n')
        f.write('\n-- Get inserted person IDs then insert emails\n')
        for e in email_inserts:
            f.write(e + '\n')

    print(f"People: {len(people_inserts)} | Emails: {len(email_inserts)} | Wrote /tmp/ai_scout_batch.sql")

if __name__ == '__main__':
    main()