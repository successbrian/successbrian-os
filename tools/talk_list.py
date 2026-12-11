#!/usr/bin/env python3
"""Canonical daily talk list for Brian.

Brian 2026-12-10: "SuccessBrian OS needs to clearly tell you what we
need to talk about day to day. you had given me a good list, then you
got all confused as hell."

Root cause this fixes: there was no single list. Chat improvised a new
slicing and new numbering every turn from memory, while the real queues
(73 held_brian PM steps, 164 pending decision_queue rows) sat unread,
chat_brief showed only the top 1 held item, and its deadlines section
read only Atlas node deadlines -- so Dec 15 PM deadlines showed as
"none on record".

Rules encoded here:
- ONE list, rendered by code from pm_steps held_brian. Chat quotes it;
  chat never re-slices or renumbers it. A filtered view keeps the
  original item numbers and says it is a view.
- Item number = PM step id. Permanent. Never reused, never renumbered.
- Fixed sections, always in this order: TONIGHT / DATED (14 days) /
  IMPORTANT UNDETERMINED / REST HELD (count only).
- Every line: [id] title | deadline if any | next action if recorded.
Deterministic, no model calls. Writes tools/pm/state/TALK_LIST.md.
"""
import os, sys
from datetime import date, timedelta
from zoneinfo import ZoneInfo
from datetime import datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "pm", "state", "TALK_LIST.md")
TZ = ZoneInfo("America/Chicago")

def render(rows, today):
    tonight = [r for r in rows if r.get("tonight") == today.isoformat()]
    dated = [r for r in rows if r.get("deadline")
             and today.isoformat() <= r["deadline"] <= (today + timedelta(days=14)).isoformat()
             and r not in tonight]
    important = [r for r in rows if r.get("priority", 0) >= 70
                 and r not in tonight and r not in dated]
    rest = [r for r in rows if r not in tonight and r not in dated and r not in important]
    def line(r):
        bits = [f"[{r['id']}] {r['title']}"]
        if r.get("deadline"): bits.append(f"deadline {r['deadline']}")
        if r.get("next"): bits.append(f"next: {r['next']}")
        return "- " + " | ".join(bits)
    out = [f"# Talk list — {today.isoformat()} (America/Chicago)",
           "One list. Item numbers are permanent PM step ids; never renumber.",
           "", f"## TONIGHT ({len(tonight)})"]
    out += [line(r) for r in tonight] or ["- nothing registered for tonight"]
    out += ["", f"## DATED, NEXT 14 DAYS ({len(dated)})"]
    out += [line(r) for r in dated] or ["- none"]
    out += ["", f"## IMPORTANT, NOT DETERMINED ({len(important)})"]
    out += [line(r) for r in important] or ["- none"]
    out += ["", f"## REST HELD FOR BRIAN: {len(rest)} items (not tonight; "
            "system handles or ages them, Brian does not rule 3,000 things)"]
    out += ["",
            "Ruling an item (chat, same pass): "
            "python3 tools/decision_queue.py --rule <item number> "
            "--ruling \"<Brian's words>\"  (writes back to the step "
            "and the decision queue, verified both sides)"]
    return "\n".join(out) + "\n"

def fetch():
    import psycopg2
    from psycopg2.extras import RealDictCursor
    conn = psycopg2.connect(dbname="ecosystem_central", user="successbrian",
                            cursor_factory=RealDictCursor)
    cur = conn.cursor()
    cur.execute("""SELECT id, title, priority,
                   payload->>'tonight' AS tonight,
                   payload->>'deadline' AS deadline,
                   COALESCE(payload->>'finish_condition',
                            payload->>'needs_from_brian') AS next
                   FROM successbrian_os.pm_steps
                   WHERE status='held_brian'
                   ORDER BY priority DESC, id""")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def selftest():
    today = date(2026, 12, 10)
    rows = [
        {"id": 1, "title": "Tonight item", "priority": 95, "tonight": "2026-12-10", "deadline": "2026-12-15", "next": "rule it"},
        {"id": 2, "title": "Dated item", "priority": 50, "tonight": None, "deadline": "2026-12-15", "next": None},
        {"id": 3, "title": "Important item", "priority": 90, "tonight": None, "deadline": None, "next": None},
        {"id": 4, "title": "Rest item", "priority": 50, "tonight": None, "deadline": None, "next": None},
    ]
    text = render(rows, today)
    assert "## TONIGHT (1)" in text and "[1] Tonight item" in text
    assert "## DATED, NEXT 14 DAYS (1)" in text and "[2] Dated item" in text
    assert "## IMPORTANT, NOT DETERMINED (1)" in text and "[3] Important item" in text
    assert "REST HELD FOR BRIAN: 1" in text and "[4]" not in text
    assert "decision_queue.py --rule <item number>" in text
    print("selftest PASS")

def main():
    if "--selftest" in sys.argv:
        selftest(); return
    today = datetime.now(TZ).date()
    text = render(fetch(), today)
    if "--check" in sys.argv:
        assert os.path.exists(OUT), "TALK_LIST.md missing"
        age = datetime.now(TZ).timestamp() - os.path.getmtime(OUT)
        assert age < 900, f"TALK_LIST.md stale {age:.0f}s"
        print(f"check PASS age={age:.0f}s"); return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f: f.write(text)
    print(text)

if __name__ == "__main__":
    main()
