#!/usr/bin/env python3
"""brian_daily_direction.py — ecosystem tells Brian what to do today.

Brian 2026-12-15: "i need more ecosystem telling me what to do"
Extends, not duplicates: talk_list.py (decisions, permanent ids),
daily_director.py (capacity buckets -> calendar todos), Wed punch list.
This renders ONE daily direction brief: priority order, plain action,
why now, time needed (recorded or honestly not recorded), options for
decisions, evidence pointer. Residue only: brian_decision items +
calendar commitments. Missed items carry forward, never vanish.
Capacity from daily_director.WEEKDAY_CAPACITY (coded, shift-aware);
no invented times. Deterministic, no model calls, read-only + state file.
"""
import os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import psycopg2
from psycopg2.extras import RealDictCursor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from daily_director import WEEKDAY_CAPACITY

TZ = ZoneInfo("America/Chicago")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "pm", "state", "DAILY_DIRECTION.md")
CAP_EXTRA = 3  # article presentation cap rides beside, not inside, direction

def main():
    now = datetime.now(TZ)
    today = now.date()
    cap = WEEKDAY_CAPACITY[today.strftime("%a").lower()]
    conn = psycopg2.connect(dbname="ecosystem_central")
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""select id, title, priority, payload from successbrian_os.pm_steps
                   where status='held_brian' order by priority desc, id""")
    held = cur.fetchall()
    cur.execute("""select id, title, event_type, event_date from successbrian_os.life_calendar
                   where event_date >= %s and event_date < %s
                   and status='scheduled' order by event_date""",
                (now - timedelta(hours=12), now + timedelta(hours=36)))
    cal = cur.fetchall()
    lines = [f"# Brian — do this today ({today} America/Chicago)",
             f"Capacity today: {cap} direction items (coded shift capacity; "
             f"sleep protected). Articles presented separately, cap {CAP_EXTRA}/day.",
             "", "## Calendar commitments (next 36h)"]
    for c in cal:
        lines.append(f"- {c['event_date'].astimezone(TZ):%a %H:%M} [{c['event_type']}] {c['title'][:110]}")
    if not cal:
        lines.append("- none recorded")
    lines += ["", f"## Direction, priority order (top {max(cap,1)}; rest carry forward)"]
    for i, r in enumerate(held[:max(cap,1)], 1):
        p = r["payload"] or {}
        why = p.get("why") or p.get("deadline") or "held for Brian, highest priority open"
        mins = p.get("minutes") or "not recorded"
        lines.append(f"{i}. [{r['id']}] {r['title'][:140]}")
        lines.append(f"   Why now: {str(why)[:140]} | Time: {mins} | Evidence: pm_steps {r['id']}")
    lines += ["", f"Carried forward: {max(len(held)-max(cap,1),0)} held items stay on the "
              "one talk list, never renumbered, never dropped.",
              "Rule an item: python3 tools/decision_queue.py --rule <id> --ruling \"<Brian words>\""]
    text = "\n".join(lines) + "\n"
    with open(OUT, "w") as f:
        f.write(text)
    print(text)
    print("DAILY_DIRECTION_OK held=%d cal=%d cap=%d" % (len(held), len(cal), cap))

if __name__ == "__main__":
    main()
