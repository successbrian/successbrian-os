#!/usr/bin/env python3
"""Huddle Quality Verifier — run after daily_cycle.py or manual huddles."""
import sys, os, psycopg2

DB_CONFIG = {"host": "localhost", "user": "successbrian", "database": "ecosystem_central"}
NOOP_MARKERS = ["[timeout]", "[huddle-turn-blocked", "Initializing agent", "Goodbye"]

def log(msg):
    print(f"[{os.path.basename(__file__)}] {msg}")

def main():
    hours = 24
    if len(sys.argv) > 2 and sys.argv[1] == "--hours":
        hours = int(sys.argv[2])

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute("""SELECT id, left_agent, right_agent, started_at, rounds_total
        FROM public.huddle_sessions WHERE status = 'active'
        AND started_at < NOW() - INTERVAL '5 minutes'""")
    orphaned = cur.fetchall()
    if orphaned:
        log(f"WARNING: {len(orphaned)} orphaned active sessions:")
        for row in orphaned:
            log(f"  {row[0]} ({row[1]}+{row[2]}) started {row[3]}, rounds={row[4]}")
    else:
        log("OK: No orphaned active sessions")

    cur.execute("""SELECT s.id, s.left_agent, s.right_agent, s.started_at, s.rounds_total
        FROM public.huddle_sessions s WHERE s.status = 'completed'
        AND s.started_at > NOW() - INTERVAL '%s hours'
        ORDER BY s.started_at DESC""" % hours)
    sessions = cur.fetchall()

    empty_count = 0
    for sid, left, right, started, rounds in sessions:
        cur.execute("""SELECT agent, content FROM public.huddle_messages
            WHERE session_id = %s AND content IS NOT NULL""", (sid,))
        messages = cur.fetchall()
        has_noop = any(any(m in (msg[1] or '') for m in NOOP_MARKERS) for msg in messages)
        has_content = any(len((msg[1] or '').strip()) > 10 for msg in messages)
        if has_noop and not has_content:
            empty_count += 1
            log(f"EMPTY: {sid} ({left}+{right}) — all turns timeout/blocked/empty")

    if empty_count == 0:
        log(f"OK: All {len(sessions)} completed huddles substantive")

    cur.execute("""SELECT session_id, agreement, COUNT(*) as cnt
        FROM public.huddle_agreements
        WHERE session_id IN (SELECT id FROM public.huddle_sessions
            WHERE started_at > NOW() - INTERVAL '%s hours')
        GROUP BY session_id, agreement HAVING COUNT(*) > 3""" % hours)
    dupes = cur.fetchall()
    if dupes:
        log(f"WARNING: {len(dupes)} duplicate agreements (pitfall #9):")
        for row in dupes[:5]:
            log(f"  Session {row[0]}: '{row[1][:80]}...' x{row[2]}")
    else:
        log("OK: No excessive agreement duplicates")

    cur.close()
    conn.close()
    log("Verification complete.")

if __name__ == "__main__":
    main()
