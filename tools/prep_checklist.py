#!/usr/bin/env python3
"""prep_checklist.py — commitment prep checklists (SuccessBrian OS).

Brian's ruling (2026-12-04): when he is DEFINITELY doing
something — a convention, a trip — the ecosystem builds a
planning checklist and keeps it in front of him, so clothes
are ready and bags are packed days ahead instead of in a
last-minute scramble. Prepared for the right things, not
for junk: a checklist is built only for a real commitment
event on his life calendar, never for calendar noise.

Homes: successbrian_os.prep_checklists + prep_items.
Loop:  prep-checklists-open (loop_registry) — the auditor
       counts overdue undone items.
Surface: `due --pulse` runs daily from cron and files a
       Lyra pulse when items come due, so the clerk's
       status surfaces them.

CLI:
  prep_checklist.py build EVENT_ID
  prep_checklist.py list
  prep_checklist.py due [--pulse]
  prep_checklist.py done ITEM_ID
  prep_checklist.py selftest
"""

import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402

# (days before the event starts, item) — the standard shape
# for a multi-day event away from home. Clothes and the bag
# start a week-plus out on purpose: the whole point is that
# nothing waits for the last minute.
TEMPLATE = [
    (-28, "Tickets / registration / badge sorted"),
    (-14, "Travel booked — there and back"),
    (-10, "Plan the clothes for each day; laundry done"),
    (-4, "Start the bag — clothes in first"),
    (-2, "Finish packing: toiletries, chargers, devices"),
    (-1, "Charge everything: phone and laptop"),
    (-1, "Lay out the travel-day clothes"),
    (-1, "Bag by the door — ID and badge inside"),
    (0, "Go day — bag, phone, charger, out the door"),
]


def items_for(start_date, today=None):
    """Pure: the (label, due_date) list for an event start."""
    today = today or dt.date.today()
    out = []
    for off, label in TEMPLATE:
        due = start_date + dt.timedelta(days=off)
        if due < today:
            due = today  # built late: surface now, never
            # silently overdue from birth
        out.append((label, due))
    return out


def build(conn, event_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id FROM successbrian_os.prep_checklists "
            "WHERE event_id = %s AND status = 'open'",
            (event_id,))
        if cur.fetchone():
            return None, "an open checklist already exists"
        # Brian's rule (2026-12-04): gated work is NOT done
        # before its gate — that includes preparing for it.
        # No prep checklist while any gate on the event is
        # pending or the event hangs off a gate event.
        cur.execute(
            "SELECT gate_name FROM life_calendar.event_gates "
            "WHERE event_id = %s AND status = 'pending'",
            (event_id,))
        pending = [r[0] for r in cur.fetchall()]
        cur.execute(
            "SELECT a.title FROM life_calendar.event_links l "
            "JOIN life_calendar.events a ON a.id = "
            "l.from_event_id WHERE l.to_event_id = %s AND "
            "l.kind = 'gated_by'", (event_id,))
        gated_by = [r[0] for r in cur.fetchall()]
        if pending or gated_by:
            blockers = pending + ["gated by: " + t
                                  for t in gated_by]
            return None, ("gated — no prep until its gate "
                          "clears (%s)" % "; ".join(blockers))
        cur.execute(
            "SELECT title, start_at, end_at FROM "
            "life_calendar.events WHERE id = %s", (event_id,))
        row = cur.fetchone()
        if not row:
            return None, "no such calendar event"
        title, start_at, end_at = row
        cur.execute(
            "INSERT INTO successbrian_os.prep_checklists "
            "(event_id, title, event_start, event_end) VALUES "
            "(%s, %s, %s, %s) RETURNING id",
            (event_id, title, start_at.date(),
             end_at.date() if end_at else start_at.date()))
        cid = cur.fetchone()[0]
        for i, (label, due) in enumerate(
                items_for(start_at.date())):
            cur.execute(
                "INSERT INTO successbrian_os.prep_items "
                "(checklist_id, label, due_date, position) "
                "VALUES (%s, %s, %s, %s)", (cid, label, due, i))
    conn.commit()
    return cid, title


def list_open(conn):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT c.id, c.title, c.event_start, "
            "count(i.id), count(i.id) FILTER (WHERE i.done) "
            "FROM successbrian_os.prep_checklists c LEFT JOIN "
            "successbrian_os.prep_items i "
            "ON i.checklist_id = c.id WHERE c.status = 'open' "
            "GROUP BY 1, 2, 3 ORDER BY c.event_start")
        return cur.fetchall()


def due_items(conn, within_days=2):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT i.id, c.title, i.label, i.due_date FROM "
            "successbrian_os.prep_items i JOIN "
            "successbrian_os.prep_checklists c "
            "ON c.id = i.checklist_id WHERE c.status = 'open' "
            "AND NOT i.done AND i.due_date <= CURRENT_DATE + %s "
            "ORDER BY i.due_date", (within_days,))
        return cur.fetchall()


def selftest():
    fails = []

    def check(cond, label):
        print(("PASS  " if cond else "FAIL  ") + label)
        if not cond:
            fails.append(label)

    start = dt.date(2027, 1, 22)
    items = items_for(start, today=dt.date(2026, 12, 4))
    check(len(items) == len(TEMPLATE), "template yields all items")
    check(items[0][1] == dt.date(2026, 12, 25),
          "badge item lands 28 days before the event")
    check(any("clothes" in l for l, _d in items),
          "clothes planning is on the list")
    check(any("bag" in l.lower() for l, _d in items),
          "packing is on the list")
    late = items_for(start, today=dt.date(2027, 1, 21))
    check(all(d >= dt.date(2027, 1, 21) for _l, d in late),
          "a late build clamps dues to today, never the past")
    print("SELFTEST %s: %d failure(s)"
          % ("FAILED" if fails else "OK", len(fails)))
    return 1 if fails else 0


def main(argv):
    if len(argv) > 1 and argv[1] == "selftest":
        return selftest()
    conn = sbos_common.connect()
    if len(argv) > 2 and argv[1] == "build":
        cid, msg = build(conn, int(argv[2]))
        print("checklist #%s: %s" % (cid, msg) if cid
              else "not built: %s" % msg)
        return 0 if cid else 1
    if len(argv) > 1 and argv[1] == "list":
        for cid, title, start, total, done in list_open(conn):
            print("#%s %s (starts %s) — %s/%s done"
                  % (cid, title, start, done, total))
        return 0
    if len(argv) > 1 and argv[1] == "due":
        rows = due_items(conn)
        for iid, title, label, due in rows:
            print("#%s [%s] %s — due %s" % (iid, title, label, due))
        print("due: %d item(s)" % len(rows))
        if "--pulse" in argv and rows:
            sbos_common.pulse(
                "prep-checklist",
                "%d prep item(s) due: %s"
                % (len(rows), "; ".join(
                    "%s (%s)" % (l, d) for _i, _t, l, d in rows)),
                {"due_items": len(rows)})
        return 0
    if len(argv) > 2 and argv[1] == "done":
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE successbrian_os.prep_items SET done = "
                "true, done_at = now() WHERE id = %s",
                (int(argv[2]),))
        conn.commit()
        print("item %s marked done" % argv[2])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
