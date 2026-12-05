#!/usr/bin/env python3
"""
FastPeopleSearch enrichment source template.
Copy and modify for new enrichment sources.
"""

import os
import time
import json
import logging
import requests
import psycopg2
import psycopg2.extras
from typing import Dict, Any, List

# ----------------------------------------------------------------------
# Config – set via environment variables in systemd service
# ----------------------------------------------------------------------
API_KEY        = os.getenv("FASTPEOPLESEARCH_API_KEY", "")
BASE_URL       = "https://api.fastpeoplesearch.com/v1/person"
REQUEST_DELAY  = float(os.getenv("FPS_REQUEST_DELAY", "1.5"))
MAX_RETRIES    = int(os.getenv("FPS_MAX_RETRIES", "3"))
BATCH_SIZE     = int(os.getenv("FPS_BATCH_SIZE", "64"))
SLEEP_IDLE     = float(os.getenv("FPS_SLEEP_IDLE", "2.0"))
MAX_EMAILS_PER_PERSON = 5

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s %(name)s - %(message)s",
)
log = logging.getLogger("fastpeoplesearch")

# ----------------------------------------------------------------------
# DB helper – uses PgBouncer on port 6432
# ----------------------------------------------------------------------
def get_dsn() -> str:
    return (
        f"host={os.getenv('PGHOST', '127.0.0.1')}"
        f" port={os.getenv('PGPORT', '6432')}"
        f" dbname={os.getenv('PGDATABASE', 'people_unified')}"
        f" user={os.getenv('PGUSER', 'successbrian')}"
        f" password={os.getenv('PGPASSWORD', '')}"
    )

def get_conn():
    return psycopg2.connect(get_dsn())

# ----------------------------------------------------------------------
# Import shared enrichment helpers from MSV scraper
# Only _write_emails and _update_people_enrichment are exported
# ----------------------------------------------------------------------
import sys
sys.path.append("/home/people_enricher/scrapers/msv")
from msv_scraper import (
    _write_emails,
    _update_people_enrichment,
    MAX_EMAILS_PER_PERSON,
)

# ----------------------------------------------------------------------
# Provider-specific fetch & normalize
# ----------------------------------------------------------------------
def fetch_person_record(person_id: int, first: str, last: str) -> Dict[str, Any]:
    """Call provider API and return normalized dict."""
    headers = {}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    params = {"first_name": first, "last_name": last}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(BASE_URL, params=params, headers=headers, timeout=15)
            if resp.status_code == 429:
                wait = int(resp.headers.get("Retry-After", REQUEST_DELAY * (2 ** attempt)))
                log.warning(f"Rate-limited (attempt {attempt}); sleeping {wait}s")
                time.sleep(wait)
                continue
            resp.raise_for_status()
            data = resp.json()

            # Normalize to internal shape expected by _update_people_enrichment
            norm = {
                "first_name": data.get("first_name", first),
                "last_name":  data.get("last_name", last),
                "street":     data.get("address", {}).get("street", ""),
                "city":       data.get("address", {}).get("city", ""),
                "state":      data.get("address", {}).get("state", ""),
                "zip":        data.get("address", {}).get("zip", ""),
                "phones":     [p for p in data.get("phones", []) if isinstance(p, str)],
                "emails":     [e for e in data.get("emails", []) if isinstance(e, str)],
                "relatives":  [r.get("name", "") for r in data.get("relatives", []) if isinstance(r, dict)],
                "raw_json":   data,
            }
            return norm
        except Exception as exc:
            log.error(f"Fetch error (attempt {attempt}): {exc}")
            if attempt < MAX_RETRIES:
                time.sleep(REQUEST_DELAY * attempt)
    return {}

def _normalise(raw: Dict) -> Dict:
    """Apply same validation/filters as other scrapers."""
    phones   = list(set(raw.get("phones", [])))
    emails   = list(set(raw.get("emails", [])))
    relatives= list(set(raw.get("relatives", [])))

    if len(emails) > MAX_EMAILS_PER_PERSON:
        emails = emails[:MAX_EMAILS_PER_PERSON]

    return {
        "first_name": raw.get("first_name", "").strip(),
        "last_name":  raw.get("last_name", "").strip(),
        "street":     raw.get("street", ""),
        "city":       raw.get("city", ""),
        "state":      raw.get("state", ""),
        "zip":        raw.get("zip", ""),
        "phones":     phones,
        "emails":     emails,
        "relatives":  relatives,
        "raw_json":   raw.get("raw_json", {}),
    }

# ----------------------------------------------------------------------
# Main worker loop
# ----------------------------------------------------------------------
def main():
    log.info("Starting enrichment worker")
    while True:
        conn = get_conn()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                # Claim pending tasks
                cur.execute(
                    """
                    WITH claimed AS (
                        SELECT id AS task_id, person_id, notes AS prompt_data
                        FROM people.tasks
                        WHERE task_type = %s
                          AND status = 'pending'
                        ORDER BY id
                        LIMIT %s
                        FOR UPDATE SKIP LOCKED
                    )
                    UPDATE people.tasks t
                    SET status = 'processing',
                        worker_id = %s,
                        assigned_to = now()
                    FROM claimed c
                    WHERE t.id = c.task_id
                    RETURNING c.task_id, c.person_id, c.prompt_data
                    """,
                    ("<task_type>", BATCH_SIZE, os.getenv("HOSTNAME", "<source>-worker")),
                )
                rows = cur.fetchall()
                if not rows:
                    log.debug("No pending tasks - sleeping")
                    time.sleep(SLEEP_IDLE)
                    conn.commit()
                    continue

                for row in rows:
                    task_id   = row["task_id"]
                    person_id = row["person_id"]
                    prompt    = row["prompt_data"] or {}
                    first = prompt.get("first_name", "")
                    last  = prompt.get("last_name", "")

                    if not first or not last:
                        log.warning(f"Task {task_id} missing name - marking failed")
                        cur.execute(
                            "UPDATE people.tasks SET status='failed', completed_at=now() WHERE id=%s",
                            (task_id,)
                        )
                        conn.commit()
                        continue

                    # Fetch & normalize
                    raw = fetch_person_record(person_id, first, last)
                    if not raw:
                        log.info(f"No data for {first} {last} (task {task_id})")
                        cur.execute(
                            "UPDATE people.tasks SET status='not_found', completed_at=now() WHERE id=%s",
                            (task_id,)
                        )
                        conn.commit()
                        continue

                    norm = _normalise(raw)

                    # Persist via shared enrichment routine
                    with conn.cursor() as cur2:
                        _update_people_enrichment(
                            conn,
                            person_id,
                            norm["phones"],
                            norm["emails"],
                            [{"street": norm["street"], "city": norm["city"], "state": norm["state"], "zip": norm["zip"]}] if norm["street"] else [],
                            norm["relatives"],
                            norm["raw_json"],
                        )

                    # Mark task done
                    cur.execute(
                        "UPDATE people.tasks SET status='done', completed_at=now() WHERE id=%s",
                        (task_id,)
                    )
                    conn.commit()
                    log.info(f"Enriched {first} {last} (task {task_id})")

        except Exception as exc:
            log.exception(f"Worker loop error: {exc}")
            time.sleep(5)
        finally:
            conn.close()

if __name__ == "__main__":
    main()