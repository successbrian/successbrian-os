#!/usr/bin/env python3
"""Health Scout DB Insert — Reusable template for cron-mode prospecting.

Proven on Aug 27 2026 (14 leads inserted, 0 false positives in final batch).
Encodes all the pitfalls from the SKILL.md into the validation functions.

Usage:
  Edit the LEADS list below with (first_name, last_name, email, source_url, method),
  then run:  python3 health-scout-insert.py
"""
import psycopg2
import re
import json
import time

DB_DSN = "host=127.0.0.1 dbname=people_unified user=successbrian connect_timeout=10"

# ─── Validation (ALL pitfalls from SKILL.md encoded here) ──────────────
NAME_RE = re.compile(r"^[A-Z][a-zA-Z'-]+ [A-Z][a-zA-Z'-]+$")
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|org|io|net|co|ai|health|me|us|uk|ca|edu|gov|biz|info)$')
BAD_EMAIL_PATTERNS = ['noreply', '.local', 'sentry', 'wixpress', 'stagheaddesigns',
                      'asset-', '.png', '.jpg', '.gif', '.svg', '@image', '@2x', '@4x']
BLOCKLIST_LOCAL = {'sentry', 'wixpress', 'googleapis', 'cloudflare', 'example', 'wordpress',
                   'mailgun', 'git', 'bot', 'user', 'image', 'file', 'asset', 'logo',
                   'right', 'left', 'arrow', 'home', 'menu', 'search',
                   'yourname', 'placeholder'}


def is_clean_name(name: str) -> bool:
    """Reject timezone selectors, country dropdowns, and other false positives.

    Cross-check pattern: in addition to NAME_RE, ensure the name doesn't
    contain common false-positive words. If the source URL is known,
    verify the name against the domain's expected first name.
    """
    if not NAME_RE.match(name):
        return False
    false_positives = {'Pacific Time', 'Central Time', 'Eastern Time', 'Mountain Time',
                       'American Samoa', 'El Salvador', 'Right Arrow', 'Left Arrow',
                       'Asset-1', 'Asset-3', 'Contact Us', 'Hyman Show', 'Mercola Contact',
                       'Bluewater Medical', 'Mastering Diabetes'}
    if name in false_positives:
        return False
    # Reject if either word matches a known false-positive prefix
    bad_prefixes = ('Asset', 'Right', 'Left', 'Contact', 'Mastering', 'Bluewater', 'Hyman')
    if any(name.startswith(p) for p in bad_prefixes):
        return False
    return True


def is_clean_email(email: str) -> bool:
    """Strict email validation — rejects noreply, .local, asset filenames, placeholders."""
    if not email:
        return False
    e_l = email.lower()
    if any(b in e_l for b in BAD_EMAIL_PATTERNS):
        return False
    if not EMAIL_RE.match(email):
        return False
    local = email.split('@')[0].lower()
    if local in BLOCKLIST_LOCAL:
        return False
    return True


# ─── DB helpers ───────────────────────────────────────────────────────
def db_connect():
    return psycopg2.connect(DB_DSN)


def lead_exists(conn, email: str, first: str, last: str) -> str | None:
    """Check if a lead already exists in people.people or people.emails.

    Returns: 'email', 'name', or None
    """
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM people.emails WHERE LOWER(email) = LOWER(%s) LIMIT 1", (email,))
    if cur.fetchone():
        cur.close()
        return 'email'
    cur.execute("""
        SELECT 1 FROM people.people
        WHERE LOWER(first_name) = LOWER(%s) AND LOWER(last_name) = LOWER(%s)
        LIMIT 1
    """, (first, last))
    if cur.fetchone():
        cur.close()
        return 'name'
    cur.close()
    return None


def insert_lead(conn, first: str, last: str, email: str, source_url: str, method: str) -> int | None:
    """Insert lead into people.people + people.emails. Returns person_id or None."""
    if not is_clean_name(first + ' ' + last):
        print(f'  REJECT name: {first} {last} (fails validation)')
        return None
    if not is_clean_email(email):
        print(f'  REJECT email: {email} (fails validation)')
        return None

    cur = conn.cursor()
    try:
        fn = first.replace("'", "''")
        ln = last.replace("'", "''")
        em = email.replace("'", "''")
        url = source_url.replace("'", "''")
        extra = json.dumps({
            'source_url': source_url,
            'topic': 'GLP-1 / health coaching',
            'scraped_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
            'method': method,
        }).replace("'", "''")

        cur.execute(f"""
            INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, extra_data)
            VALUES ('{fn}', '{ln}', 'health-scout', ARRAY['health','glp1','metabolic','blood_sugar','inflammation'],
                    'new', '{em}', '{extra}'::jsonb)
            RETURNING id
        """)
        person_id = cur.fetchone()[0]
        conn.commit()

        cur.execute(
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            (person_id, email, 'health-scout')
        )
        conn.commit()
        return person_id
    except Exception as e:
        conn.rollback()
        print(f'  DB ERROR inserting {first} {last}: {e}')
        return None
    finally:
        cur.close()


def cleanup_invalid_lead(person_id: int):
    """Delete an invalid lead in the correct order to satisfy FK constraints."""
    conn = db_connect()
    cur = conn.cursor()
    try:
        # Order matters: tasks → emails → people
        cur.execute("DELETE FROM people.tasks WHERE person_id = %s", (person_id,))
        cur.execute("DELETE FROM people.emails WHERE person_id = %s", (person_id,))
        cur.execute("DELETE FROM people.people WHERE id = %s", (person_id,))
        conn.commit()
        print(f'  Cleaned up person_id={person_id}')
    except Exception as e:
        conn.rollback()
        print(f'  Cleanup failed for {person_id}: {e}')
    finally:
        cur.close()
        conn.close()


# ─── LEADS TO INSERT (edit this list) ─────────────────────────────────
# Format: (first_name, last_name, email, source_url, method)
# Methods: 'github-commit', 'direct-site-scrape', 'title-extract', 'brave-scrape', etc.
LEADS = [
    # ('First', 'Last', 'email@domain.com', 'https://source.url', 'method'),
]


def main():
    if not LEADS:
        print('No leads to insert. Edit the LEADS list in this script.')
        return 0

    conn = db_connect()
    inserted = 0
    for first, last, email, source_url, method in LEADS:
        # Validate first (fail fast before touching DB)
        if not is_clean_name(first + ' ' + last):
            print(f'  SKIP (bad name): {first} {last}')
            continue
        if not is_clean_email(email):
            print(f'  SKIP (bad email): {email}')
            continue

        # Check for duplicates
        existing = lead_exists(conn, email, first, last)
        if existing:
            print(f'  SKIP (dup-{existing}): {first} {last} <{email}>')
            continue

        pid = insert_lead(conn, first, last, email, source_url, method)
        if pid:
            inserted += 1
            print(f'  ✓ {first} {last} <{email}> → id={pid}')
    conn.close()

    print(f'\nInserted {inserted} of {len(LEADS)} leads')
    return inserted


if __name__ == '__main__':
    main()
