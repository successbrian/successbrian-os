#!/usr/bin/env python3
"""
Holehe Task Generator — Standalone service that runs every 5 minutes.
Creates holehe_enrich tasks for all people with emails but no holehe results.
Runs as systemd service, independent of MSV pipeline.
"""

import os
import time
import signal
import sys
import logging
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor

# ── Config ─────────────────────────────────────────────────────────────────
PG_CONN = os.environ.get(
    "PG_CONN",
    "host=/var/run/postgresql dbname=people_unified user=successbrian",
)

SLEEP_INTERVAL = int(os.environ.get("SLEEP_INTERVAL", "300"))  # 5 minutes
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "500"))  # max tasks per cycle
MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "3"))
RETRY_BACKOFF = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [holehe-task-generator] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("holehe-task-generator")

running = True


def handle_signal(signum, frame):
    global running
    log.info("Signal received, shutting down...")
    running = False


signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT, handle_signal)


def get_db():
    for attempt in range(1, 4):
        try:
            conn = psycopg2.connect(PG_CONN, cursor_factory=RealDictCursor)
            conn.autocommit = False
            return conn
        except Exception as exc:
            wait = RETRY_BACKOFF * (2 ** (attempt - 1))
            log.warning("DB connect failed attempt=%s/3 err=%s", attempt, exc)
            time.sleep(wait)
    raise RuntimeError("Database connect failed after retries")


def count_missing_holehe():
    """Count people with emails but no holehe_enrich task (pending or completed)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(DISTINCT e.person_id) as missing_count
                FROM people.emails e
                WHERE NOT EXISTS (
                    SELECT 1 FROM people.tasks t
                    WHERE t.person_id = e.person_id
                    AND t.task_type = 'holehe_enrich'
                    AND t.status IN ('pending', 'completed', 'in_progress')
                )
                AND e.email IS NOT NULL
                AND e.email != ''
            """)
            return cur.fetchone()["missing_count"]


def count_failed_holehe():
    """Count holehe_enrich tasks that failed and could be retried."""
    with get_db() as conn:
        with conn.cursor() as cur:
            # Check if retry_count column exists
            cur.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_schema = 'people' AND table_name = 'tasks' 
                AND column_name IN ('retry_count', 'error_message', 'worker_id')
            """)
            cols = {row["column_name"] for row in cur.fetchall()}
            has_retry = 'retry_count' in cols
            has_error = 'error_message' in cols
            has_worker = 'worker_id' in cols
            
            if has_retry:
                cur.execute("""
                    SELECT COUNT(*) as failed_count
                    FROM people.tasks
                    WHERE task_type = 'holehe_enrich'
                    AND status = 'failed'
                    AND (retry_count IS NULL OR retry_count < 3)
                """)
            else:
                cur.execute("""
                    SELECT COUNT(*) as failed_count
                    FROM people.tasks
                    WHERE task_type = 'holehe_enrich'
                    AND status = 'failed'
                """)
            result = cur.fetchone()
            return result["failed_count"] if result else 0


def create_holehe_tasks_batch(conn, person_ids):
    """Create holehe_enrich tasks for a batch of person_ids."""
    created = 0
    with conn.cursor() as cur:
        for pid in person_ids:
            # Check if task already exists (pending/in_progress/completed)
            cur.execute("""
                SELECT 1 FROM people.tasks
                WHERE person_id = %s AND task_type = 'holehe_enrich'
                AND status IN ('pending', 'in_progress', 'completed')
            """, [pid])
            if cur.fetchone():
                continue
            
            # Insert new task
            cur.execute("""
                INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
                VALUES (%s, 'holehe_enrich', 'pending', 50, 'holehe_task_generator')
                ON CONFLICT DO NOTHING
            """, [pid])
            if cur.rowcount > 0:
                created += 1
    return created


def retry_failed_holehe_tasks(conn, max_retries=MAX_RETRIES):
    """Reset failed holehe tasks for retry."""
    with conn.cursor() as cur:
        # Check which columns exist
        cur.execute("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_schema = 'people' AND table_name = 'tasks' 
            AND column_name IN ('retry_count', 'error_message', 'worker_id')
        """)
        cols = {row["column_name"] for row in cur.fetchall()}
        has_retry = 'retry_count' in cols
        has_error = 'error_message' in cols
        has_worker = 'worker_id' in cols
        
        set_parts = ["status = 'pending'", "assigned_to = NULL"]
        if has_retry:
            set_parts.append("retry_count = COALESCE(retry_count, 0) + 1")
        if has_worker:
            set_parts.append("worker_id = NULL")
        if has_error:
            set_parts.append("error_message = NULL")
        
        where_parts = ["task_type = 'holehe_enrich'", "status = 'failed'"]
        if has_retry:
            where_parts.append("(retry_count IS NULL OR retry_count < %s)")
            params = [max_retries]
        else:
            params = []
        
        query = f"""
            UPDATE people.tasks
            SET {', '.join(set_parts)}
            WHERE {' AND '.join(where_parts)}
        """
        cur.execute(query, params)
        return cur.rowcount


def run_cycle():
    """Run one generation cycle."""
    start = datetime.now()
    
    # 1. Count missing
    missing = count_missing_holehe()
    failed = count_failed_holehe()
    log.info("Cycle start: missing=%s failed=%s", missing, failed)
    
    if missing == 0 and failed == 0:
        log.info("Nothing to do")
        return
    
    # 2. Handle failed retries first
    if failed > 0:
        with get_db() as conn:
            retried = retry_failed_holehe_tasks(conn)
            conn.commit()
            log.info("Retried %s failed holehe tasks", retried)
    
    # 3. Create tasks for missing people (in batches)
    if missing > 0:
        with get_db() as conn:
            # Get person_ids in batches
            offset = 0
            total_created = 0
            
            while True:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT DISTINCT e.person_id
                        FROM people.emails e
                        WHERE NOT EXISTS (
                            SELECT 1 FROM people.tasks t
                            WHERE t.person_id = e.person_id
                            AND t.task_type = 'holehe_enrich'
                            AND t.status IN ('pending', 'completed', 'in_progress')
                        )
                        AND e.email IS NOT NULL AND e.email != ''
                        ORDER BY e.person_id
                        LIMIT %s OFFSET %s
                    """, [BATCH_SIZE, offset])
                    person_ids = [row["person_id"] for row in cur.fetchall()]
                
                if not person_ids:
                    break
                
                # Create tasks for this batch
                with conn.cursor() as cur:
                    for pid in person_ids:
                        cur.execute("""
                            SELECT 1 FROM people.tasks
                            WHERE person_id = %s AND task_type = 'holehe_enrich'
                            AND status IN ('pending', 'in_progress', 'completed')
                        """, [pid])
                        if cur.fetchone():
                            continue
                        
                        cur.execute("""
                            INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
                            VALUES (%s, 'holehe_enrich', 'pending', 50, 'holehe_task_generator')
                            ON CONFLICT DO NOTHING
                        """, [pid])
                        if cur.rowcount > 0:
                            total_created += 1
                
                conn.commit()
                offset += BATCH_SIZE
                log.info("Batch created %s tasks (total this cycle: %s)", len(person_ids), total_created)
                
                if len(person_ids) < BATCH_SIZE:
                    break
                
                # Small delay between batches to avoid lock contention
                time.sleep(0.5)
        
        log.info("Total holehe tasks created this cycle: %s", total_created)
    
    elapsed = (datetime.now() - start).total_seconds()
    log.info("Cycle complete in %.1fs", elapsed)


def main():
    log.info("=== Holehe Task Generator starting ===")
    log.info("Interval: %ss, Batch size: %s", SLEEP_INTERVAL, BATCH_SIZE)
    
    while running:
        try:
            run_cycle()
        except Exception as exc:
            log.exception("Cycle error: %s", exc)
        
        if running:
            log.info("Sleeping %ss...", SLEEP_INTERVAL)
            for _ in range(SLEEP_INTERVAL):
                if not running:
                    break
                time.sleep(1)
    
    log.info("=== Holehe Task Generator stopped ===")


if __name__ == "__main__":
    main()