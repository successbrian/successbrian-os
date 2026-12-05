#!/usr/bin/env python3
"""
Check for orphaned in_progress tasks across enrichment task types.

Orphaned tasks are those stuck in 'in_progress' status with no active worker
processing them. This happens when a worker exits (gracefully or crashed) between
claiming a task and marking it complete. The enrichment-service-monitor only
checks 'pending' tasks, so orphans are invisible to normal monitoring.

Usage:
    python3 scripts/check-orphaned-tasks.py                    # report all orphaned tasks
    python3 scripts/check-orphaned-tasks.py --reset            # reset orphans to pending
    python3 scripts/check-orphaned-tasks.py --task-type msv_enrich  # check specific type
    python3 scripts/check-orphaned-tasks.py --threshold 3600   # flag tasks stuck >1h
"""
import argparse
import psycopg2
import sys
from datetime import timedelta

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5432,
    "dbname": "people_unified",
    "user": "successbrian",
    "connect_timeout": 5,
    "options": "-c statement_timeout=10000 -c jit=off",
}

DEFAULT_TASK_TYPES = [
    "vera_enrich", "msv_enrich", "verified_msv_enrich", "holehe_enrich",
    "enrich", "maigret_enrich", "social_enrich", "tt_enrich",
    "fec_deep_enrich", "org_enrich", "msv_lookup",
]

def connect():
    return psycopg2.connect(**DB_CONFIG)

def check_orphaned(task_type=None, threshold_seconds=0, dry_run=True):
    conn = connect()
    cur = conn.cursor()
    types = [task_type] if task_type else DEFAULT_TASK_TYPES
    placeholders = ",".join(["%s"] * len(types))

    cur.execute(f"""
        SELECT task_type, id, status, worker_id, assigned_to, created_at, completed_at,
               EXTRACT(EPOCH FROM (NOW() - COALESCE(completed_at, created_at)))::int as seconds_stuck
        FROM people.tasks
        WHERE task_type IN ({placeholders})
          AND status = 'in_progress'
          AND (worker_id IS NULL OR worker_id = '')
        ORDER BY created_at DESC
    """, types)
    orphans = cur.fetchall()

    cur.execute(f"""
        SELECT task_type, COUNT(*), COUNT(*) FILTER (WHERE worker_id IS NOT NULL AND worker_id != '')
        FROM people.tasks
        WHERE task_type IN ({placeholders})
          AND status = 'in_progress'
        GROUP BY task_type
    """, types)
    in_progress_summary = cur.fetchall()
    cur.close()
    conn.close()

    print(f"=== Orphaned Tasks Report ({datetime.now().isoformat()}) ===")
    print(f"Dry run: {dry_run}  (use --reset to fix)")
    print(f"Threshold: {threshold_seconds}s")
    print()

    if not orphans:
        print("No orphaned in_progress tasks found.")
    else:
        print(f"Found {len(orphans)} orphaned in_progress tasks (no worker_id):")
        for row in orphans:
            task_type, task_id, status, worker_id, assigned_to, created_at, completed_at, seconds = row
            if threshold_seconds > 0 and seconds < threshold_seconds:
                continue
            age = str(timedelta(seconds=seconds))
            print(f"  id={task_id}  type={task_type}  created={created_at}  stuck={age}")

        if not dry_run:
            reset_count = 0
            for row in orphans:
                if threshold_seconds > 0 and row[7] < threshold_seconds:
                    continue
                conn = connect()
                cur = conn.cursor()
                cur.execute("""
                    UPDATE people.tasks SET status='pending', worker_id=NULL, completed_at=NULL
                    WHERE id=%s AND status='in_progress' AND (worker_id IS NULL OR worker_id='')
                """, (row[1],))
                conn.commit()
                reset_count += cur.rowcount
                cur.close()
                conn.close()
            print(f"Reset {reset_count} tasks to pending")

    print()
    print("In-Progress Summary by Type (with workers):")
    for row in in_progress_summary:
        ttype, total, with_worker = row
        without_worker = total - with_worker
        flag = "  <-- ORPHANS" if without_worker > 0 else ""
        print(f"  {ttype:<20}  {total:>6} in_progress  ({with_worker} with worker, {without_worker} without){flag}")

    return len(orphans)

def main():
    parser = argparse.ArgumentParser(description="Check for orphaned in_progress enrichment tasks")
    parser.add_argument("--reset", action="store_true", help="Reset orphaned tasks to pending (default: dry run)")
    parser.add_argument("--task-type", "-t", help="Check only this task type")
    parser.add_argument("--threshold", "-T", type=int, default=0, help="Only report tasks stuck > N seconds")
    args = parser.parse_args()

    from datetime import datetime
    count = check_orphaned(
        task_type=args.task_type,
        threshold_seconds=args.threshold,
        dry_run=not args.reset,
    )
    sys.exit(0 if count == 0 else 1)

if __name__ == "__main__":
    main()
