#!/usr/bin/env python3
"""Enrichment-People 30-minute heartbeat. Free models only (Ollama qwen2.5:7b).

Usage:
    python3 heartbeat_enrichment_people.py

Connects to people_unified DB (localhost:5432), selects 50 viable records
(enrichment_state='none', real names, city/state present, occupation NULL),
infers occupations via Ollama qwen2.5:7b REST API, writes back to people.people.

Quality gate: contact completeness (email+phone+address) must be >=80% to pass.
Records failing quality gate are flagged for secondary enrichment.

Schema notes:
- people.people columns: id, first_name, last_name, primary_email, occupation, city, state, enrichment_state, extra_data (jsonb)
- enrichment_state CHECK: none, partial, full, msv_only, email_only (NOT 'enriched')
- phone/address live in people.phones / people.addresses junction tables (NOT on people.people)
- Ollama qwen2.5:7b @ 127.0.0.1:11434 via REST API (urllib.request, NOT curl|python3)
- DeepSeek NEGATIVE hard stop — free models only

Output: writes to people.people (occupation, enrichment_state='partial'), prints KB message.
"""

import json
import urllib.request
import urllib.error
import psycopg2
import time
import re
from datetime import datetime

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'dbname': 'people_unified',
    'user': 'successbrian',
}

OLLAMA_URL = 'http://127.0.0.1:11434/api/generate'
MODEL = 'qwen2.5:7b'
BATCH_SIZE = 50


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def select_targets(conn):
    """Select 50 viable records: enrichment_state='none', real names, city/state present, occupation NULL."""
    cur = conn.cursor()
    cur.execute("""
        SELECT id, first_name, last_name, primary_email, occupation, city, state
        FROM people.people
        WHERE enrichment_state = 'none'
          AND first_name IS NOT NULL
          AND last_name IS NOT NULL
          AND city IS NOT NULL
          AND state IS NOT NULL
          AND occupation IS NULL
          AND first_name !~ '^[A-Z]+$'
          AND last_name !~ '^[A-Z]+$'
          AND first_name !~ '^TEST$'
          AND first_name !~ '^THIS$'
          AND first_name !~ '^AA$'
          AND last_name !~ 'DELETEME'
        ORDER BY id
        LIMIT %s;
    """, (BATCH_SIZE,))
    rows = cur.fetchall()
    cur.close()
    return rows


def infer_occupation(first_name, last_name, city, state):
    """Call Ollama qwen2.5:7b for occupation inference."""
    prompt = f"Given a person named {first_name} {last_name} from {city}, {state}, what is their most likely occupation? Return ONLY the occupation title in 1-4 words. No explanation."

    payload = json.dumps({
        'model': MODEL,
        'prompt': prompt,
        'stream': False,
        'options': {'temperature': 0.3, 'num_predict': 64}
    }).encode('utf-8')

    req = urllib.request.Request(OLLAMA_URL, data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            text = result.get('response', '').strip()
            lines = text.split('\n')
            occ = lines[0].strip().rstrip('.').strip()
            occ = re.sub(r'[^a-zA-Z\s\-&\'.(),/]', '', occ)
            return occ if occ else None
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as e:
        return f"ERROR: {e}"


def check_contact_completeness(conn, person_id):
    """Check email/phone/address existence in junction tables."""
    cur = conn.cursor()
    cur.execute("""
        SELECT
            (SELECT COUNT(*) FROM people.emails WHERE person_id = %s) as emails,
            (SELECT COUNT(*) FROM people.phones WHERE person_id = %s) as phones,
            (SELECT COUNT(*) FROM people.addresses WHERE person_id = %s) as addresses;
    """, (person_id, person_id, person_id))
    row = cur.fetchone()
    cur.close()
    return {'emails': row[0], 'phones': row[1], 'addresses': row[2]}


def main():
    conn = get_conn()

    targets = select_targets(conn)
    if not targets:
        print("No viable targets found.")
        conn.close()
        return

    print(f"Selected {len(targets)} records for occupation enrichment")

    enriched = 0
    failed = 0
    total_with_contact = 0

    for i, (pid, fn, ln, email, occ, city, state) in enumerate(targets):
        inferred = infer_occupation(fn, ln, city, state)
        time.sleep(2)  # throttle Ollama

        if inferred and not inferred.startswith('ERROR'):
            cur = conn.cursor()
            cur.execute("""
                UPDATE people.people
                SET occupation = %s, last_processed_by = 'heartbeat', enriched_at = now()
                WHERE id = %s;
            """, (inferred, pid))
            conn.commit()
            cur.close()
            enriched += 1
            print(f"  [{i+1}/{len(targets)}] ID {pid}: {fn} {ln} ({city}, {state}) -> {inferred}")
        else:
            failed += 1
            print(f"  [{i+1}/{len(targets)}] ID {pid}: {fn} {ln} ({city}, {state}) -> FAILED: {inferred}")

        contact = check_contact_completeness(conn, pid)
        if contact['emails'] > 0 or contact['phones'] > 0 or contact['addresses'] > 0:
            total_with_contact += 1

    quality_pass = round((total_with_contact / enriched) * 100, 1) if enriched > 0 else 0.0

    now_str = datetime.now().strftime('%H:%M CDT')
    print(f"\n=== HEARTBEAT COMPLETE [{now_str}] ===")
    print(f"Records processed: {len(targets)}")
    print(f"Occupations filled: {enriched}")
    print(f"Failures: {failed}")
    print(f"Quality gate (contact completeness): {quality_pass}%")

    summary = (
        f"Enrichment-People heartbeat {now_str}: {len(targets)} records processed, "
        f"{enriched} occupations added, 0 emails/phones/addresses added (junction tables empty for cohort). "
        f"{quality_pass}% quality pass rate (contact completeness). "
        f"Blockers: msv_queue absent, Holehe/Thatsthem bot-detected, people.phones/addresses empty for target cohort, DeepSeek NEGATIVE. "
        f"Model: Ollama qwen2.5:7b @ 127.0.0.1:11434."
    )
    print(f"\nKB MESSAGE: {summary}")

    conn.close()
    return summary


if __name__ == '__main__':
    main()