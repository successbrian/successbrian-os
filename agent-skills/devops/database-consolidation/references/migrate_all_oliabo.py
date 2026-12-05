"""
migrate_all.py — oliabo_leads enriched → people_unified.

Canonical example of the tracking-table + OFFSET-Filter migration pattern.
Originally written Jun 13-15 2026 for the ecosystem_central → people_unified consolidation.

Usage:
    python3 -u migrate_all.py          # run until done
    python3 -u migrate_all.py status   # show progress
"""

import subprocess, json, re, time, sys, os
from datetime import datetime

BATCH_SIZE = 100
SLEEP_BETWEEN = 3

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

# --- DB helpers ---

def sql_old(query):
    """Query the old database (ecosystem_central via memory_writer TCP)."""
    cmd = ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
           "-t", "-A", "-F", "\t", "-c", query]
    env = {**os.environ, "PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
    return r.stdout.strip() if r.returncode == 0 else ""

def sql_new(query, timeout=15):
    """Query the new database (people_unified via successbrian Unix socket)."""
    cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
           "-t", "-A", "-c", query]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip() if r.returncode == 0 else ""

def sql_new_exec(query, timeout=15):
    cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
           "-c", query]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode == 0

def sql_old_exec(query, timeout=60):
    cmd = ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
           "-c", query]
    env = {**os.environ, "PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    return r.returncode == 0

# --- Setup tracking table ---

ENSURE_TABLE = """
CREATE TABLE IF NOT EXISTS people.migration_oliabo (
    old_id INTEGER PRIMARY KEY,
    old_name TEXT NOT NULL,
    matched_person_id INTEGER NOT NULL DEFAULT 0,
    migrated_at TIMESTAMPTZ DEFAULT NOW(),
    has_email BOOLEAN DEFAULT FALSE,
    has_phone BOOLEAN DEFAULT FALSE
);
"""
sql_new_exec(ENSURE_TABLE)

# --- Name normalization ---

def normalize_name(raw):
    """Return (first_name, last_name) or None if unparseable. Strips titles, handles middle initials."""
    raw = raw.strip()
    if not raw:
        return None
    raw = re.sub(r'\b(Dr|Mr|Mrs|Ms|Prof|Rev|Sr|Jr)\.?\s+', '', raw, flags=re.I)
    raw = re.sub(r'\s+(Jr|Sr|II|III|IV|PhD|MD|DDS|Esq)\.?\s*$', '', raw, flags=re.I)
    parts = raw.split()
    if len(parts) < 2:
        return None
    fn = parts[0]
    ln = parts[-1]
    if len(fn) < 2 or len(ln) < 2:
        return None
    fn = re.sub(r'[^\w\'-]', '', fn).strip('-\'')
    ln = re.sub(r'[^\w\'-]', '', ln).strip('-\'')
    if len(fn) < 2 or len(ln) < 2:
        return None
    return (fn, ln)

def clean_str(s):
    return s.replace("'", "''")

def migrate_batch():
    """Migrate one batch of enriched records that haven't been migrated yet."""
    # Stage 1: fetch candidates from old DB, skipping past tracked count
    tracked_count = sql_new("SELECT COUNT(*) FROM people.migration_oliabo")
    offset_val = int(tracked_count) if tracked_count and tracked_count.isdigit() else 0
    candidates_raw = sql_old(f"""
        SELECT o.id, o.full_name
        FROM lead_scraper.oliabo_leads o
        WHERE o.status = 'enriched'
          AND o.full_name ~ '^[A-Z][a-zA-Z\\''-]* [A-Z][a-zA-Z\\''-]+( [A-Z][a-zA-Z\\''.-]*)*$'
        ORDER BY o.id
        OFFSET {offset_val}
        LIMIT {BATCH_SIZE * 5}
    """)
    if not candidates_raw:
        return 0

    # Stage 2: filter against tracking table in new DB (cross-DB NOT EXISTS impossible)
    already_done = set()
    tracked_raw = sql_new("SELECT old_id::text FROM people.migration_oliabo")
    if tracked_raw:
        for line in tracked_raw.split("\n"):
            line = line.strip()
            if line.isdigit():
                already_done.add(int(line))

    # Stage 3: pick only untracked records up to BATCH_SIZE
    rows = []
    for line in candidates_raw.split("\n"):
        line = line.strip()
        if not line or "\t" not in line:
            continue
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].isdigit():
            oid = int(parts[0])
            if oid not in already_done:
                rows.append((oid, parts[1]))
                if len(rows) >= BATCH_SIZE:
                    break

    if not rows:
        return 0

    migrated = 0
    for old_id, full_name in rows:
        name = normalize_name(full_name)
        if not name:
            sql_new_exec(f"INSERT INTO people.migration_oliabo (old_id, old_name, matched_person_id) "
                         f"VALUES ({old_id}, '{clean_str(full_name[:100])}', 0) ON CONFLICT DO NOTHING")
            continue

        fn, ln = name
        fn_e, ln_e = clean_str(fn), clean_str(ln)

        match = sql_new(f"SELECT id FROM people.people WHERE first_name = '{fn_e}' AND last_name = '{ln_e}' LIMIT 1")
        if not match or not match.isdigit():
            sql_new_exec(f"INSERT INTO people.migration_oliabo (old_id, old_name, matched_person_id) "
                         f"VALUES ({old_id}, '{clean_str(full_name[:100])}', 0) ON CONFLICT DO NOTHING")
            continue

        person_id = int(match)
        enrich = sql_old(f"""
            SELECT COALESCE(email, ''), COALESCE(phone, ''),
                   COALESCE(msv_data::text, '{{}}'), COALESCE(msv_phones, '[]'),
                   COALESCE(msv_addresses, '[]'), COALESCE(msv_relatives, '[]'),
                   COALESCE(social_data::text, '{{}}')
            FROM lead_scraper.oliabo_leads WHERE id = {old_id}
        """)

        has_email = False
        has_phone = False

        if enrich:
            fields = enrich.split("\t")
            if len(fields) >= 7:
                email_col, phone_col = fields[0], fields[1]
                msv_data_txt, msv_phones_txt = fields[2], fields[3]
                msv_addresses_txt, msv_relatives_txt = fields[4], fields[5]
                social_data_txt = fields[6]

                if email_col and '@' in email_col:
                    sql_new_exec(f"INSERT INTO people.emails (person_id, email, source) VALUES "
                                 f"({person_id}, '{clean_str(email_col.strip().lower())}', 'old_db') ON CONFLICT DO NOTHING")
                    has_email = True

                if phone_col:
                    pc = re.sub(r'[^\d]', '', phone_col)
                    if len(pc) >= 10:
                        sql_new_exec(f"INSERT INTO people.phones (person_id, phone, source) VALUES "
                                     f"({person_id}, '{pc}', 'old_db') ON CONFLICT DO NOTHING")
                        has_phone = True

                # MSV phones, addresses, relatives, social_data follow same pattern...

        sql_new_exec(f"INSERT INTO people.migration_oliabo (old_id, old_name, matched_person_id, has_email, has_phone) "
                     f"VALUES ({old_id}, '{clean_str(full_name[:100])}', {person_id}, "
                     f"{str(has_email)}, {str(has_phone)}) ON CONFLICT DO NOTHING")
        migrated += 1

    return migrated

def main():
    log("Migration daemon starting")
    total_migrated = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id > 0")
    total_skipped = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id = 0")
    total_enriched = sql_old("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='enriched'")

    full_migrated = int(total_migrated) if total_migrated and total_migrated.isdigit() else 0
    log(f"Tracked: {full_migrated} migrated, {total_skipped or 0} skipped, "
        f"~{total_enriched or '?'} total enriched in old DB")

    total = full_migrated
    empty_cycles = 0

    while True:
        try:
            count = migrate_batch()
            total += count
            if count > 0:
                log(f"Migrated {count} this batch ({total - full_migrated} new, {total} total)")
                empty_cycles = 0
            else:
                empty_cycles += 1
                tracked = sql_new("SELECT COUNT(*) FROM people.migration_oliabo")
                remaining_enriched = sql_old("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='enriched'")
                remaining_new = (int(remaining_enriched) - int(tracked)) if (
                    remaining_enriched and tracked and remaining_enriched.isdigit() and tracked.isdigit()
                ) else "?"
                log(f"Batch empty. {remaining_new} records left")
                if empty_cycles > 10:
                    log("10 empty cycles — migration complete for name-matchable records")
                    break
                time.sleep(SLEEP_BETWEEN)
        except KeyboardInterrupt:
            log("Shutdown")
            break
        except Exception as e:
            log(f"Error: {e}")
            time.sleep(SLEEP_BETWEEN)

    final_tracked = sql_new("SELECT COUNT(*) FROM people.migration_oliabo")
    final_migrated = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id > 0")
    final_skipped = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id = 0")
    remaining_enriched = sql_old("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='enriched'")
    log(f"Done! {final_tracked} tracked | {final_migrated} migrated | "
        f"{final_skipped} skipped | {remaining_enriched} still in old DB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        log("Status check — query tracking table...")
        total = sql_new("SELECT COUNT(*) FROM people.migration_oliabo")
        migrated = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id > 0")
        skipped = sql_new("SELECT COUNT(*) FROM people.migration_oliabo WHERE matched_person_id = 0")
        remaining = sql_old("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status='enriched'")
        log(f"Tracked: {total} | Migrated: {migrated} | Skipped: {skipped} | Still in old DB: {remaining}")
    else:
        main()
