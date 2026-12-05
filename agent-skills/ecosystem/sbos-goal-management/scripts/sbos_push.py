#!/usr/bin/env python3
"""
SBOS Goal Push — Daily cron
Checks for missed target dates and pushes them forward.
Schedule: 5c189955e73a, daily 7am CT
Log: /home/successbrian/scripts/sbos_push/push.log
DB: ecosystem_central, altair schema (altair owns all sbos_ tables)
"""
import sys
import psycopg2
from datetime import date, timedelta

DB = "host=127.0.0.1 port=5432 dbname=ecosystem_central user=successbrian"
PUSH_DAYS = 3

def log(msg):
    ts = date.today().isoformat()
    line = f"[{ts}] {msg}"
    print(line)
    with open("/home/successbrian/scripts/sbos_push/push.log", "a") as f:
        f.write(line + "\n")

def push_entity(conn, table, col_id, entity_id, old_date, new_date, reason, entity_name):
    cur = conn.cursor()
    cur.execute(f"UPDATE {table} SET target_date = %s, updated_at = NOW() WHERE {col_id} = %s", (new_date, entity_id))
    cur.execute("""
        INSERT INTO successbrian_os.goal_push_log (entity_type, old_date, new_date, reason)
        VALUES (%s, %s, %s, %s)
    """, (entity_name, old_date, new_date, reason))
    conn.commit()
    log(f"  PUSHED {entity_name} [{entity_id}] {old_date} -> {new_date}: {reason}")

def main():
    conn = psycopg2.connect(DB)
    today = date.today()
    pushed = []

    for table, col_id, entity_name in [
        ("successbrian_os.sbos_goals", "id", "goal"),
        ("successbrian_os.sbos_projects", "id", "project"),
        ("successbrian_os.tasks", "id", "task"),
    ]:
        cur = conn.cursor()
        cur.execute(f"""
            SELECT id, 
                   COALESCE({table.split('.')[1]}_name, project_name, task_name, 'unnamed'),
                   target_date, status
            FROM {table}
            WHERE target_date IS NOT NULL
              AND target_date < %s
              AND status NOT IN ('completed','cancelled','blocked')
            ORDER BY target_date
        """, (today,))

        for row in cur.fetchall():
            eid, name, tgt, status = row
            push_to = tgt + timedelta(days=PUSH_DAYS)
            reason = f"Missed target {tgt}"
            push_entity(conn, table, col_id, eid, tgt, push_to, reason, f"{entity_name}:{name}")
            if status not in ('at_risk',):
                conn.cursor().execute(f"UPDATE {table} SET status='at_risk' WHERE id=%s", (eid,))
                conn.commit()
            pushed.append((entity_name, name))

    conn.close()

    if pushed:
        log(f"PUSH COMPLETE: {len(pushed)} entities pushed")
        for t, n in pushed:
            log(f"  {t}: {n}")
    else:
        log("PUSH COMPLETE: No entities needed pushing")

    return 0

if __name__ == "__main__":
    sys.exit(main())
