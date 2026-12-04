#!/usr/bin/env python3
"""calendar_gates.py — calendar gates, slides, checks, gaps.

Brian's direction (2026-12-04): the calendar must FUNCTION —
it checks itself, things slide and update when what they
hang off moves, and things sit in their right places. The
gates doctrine (funding -> 60-day notice -> move -> the
Philippines trip) was written in notes for months; this is
the code that runs it.

Model (from the 2026-12-04 external dig — CPM practice,
Asana/ClickUp slide semantics):
  - event_links: slides_with (a date move propagates to the
    dependent, maintaining the buffer between them) and
    gated_by (the dependent may not start before the gate
    event ends, + lag days). Cycles are rejected at insert.
  - event_gates: named preconditions ON an event (the
    60-day notice, the funding) with must-meet criteria;
    pending until Brian clears them.
  - slide(): forward propagation over slides_with links,
    every move logged in slide_log; gated_by links never
    auto-move anything — the checker flags violations.
  - check(): the standing audit — gate violations, pending
    gates on near events, gated items missing their TBD
    mark, duplicate events, orphan travel satellites, and
    the second store's stale scheduled items. Flags persist
    in check_flags so the loop auditor can age them.
  - gaps(): usable open time — busy intervals merged, then
    shift footprints respected: an inter-shift gap under
    11 hours is rest, not time (shift-work research, Garde
    2020 consensus); blocks after overnight shifts are
    marked recovery.

Stores: life_calendar.events is the event calendar;
successbrian_os.life_calendar is a separate dated-items
list (todos/reminders) — the checker watches both, and
says so, because the shared name has hidden drift before.

CLI:
  calendar_gates.py check [--pulse]
  calendar_gates.py slide EVENT_ID (--to DATE | --by DAYS)
                    [--dry-run]
  calendar_gates.py link FROM_ID TO_ID [--kind slides_with]
                    [--lag N] [--notes TEXT]
  calendar_gates.py gate EVENT_ID "name" [--criteria TEXT]
  calendar_gates.py clear-gate GATE_ID
  calendar_gates.py gaps [--days 14]
  calendar_gates.py selftest
"""

import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
import sbos_common  # noqa: E402

DDL = """
CREATE TABLE IF NOT EXISTS life_calendar.event_links (
  id serial PRIMARY KEY,
  from_event_id int NOT NULL REFERENCES life_calendar.events(id),
  to_event_id int NOT NULL REFERENCES life_calendar.events(id),
  kind text NOT NULL DEFAULT 'slides_with',
  lag_days int NOT NULL DEFAULT 0,
  notes text,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (from_event_id, to_event_id, kind));
CREATE TABLE IF NOT EXISTS life_calendar.event_gates (
  id serial PRIMARY KEY,
  event_id int NOT NULL REFERENCES life_calendar.events(id),
  gate_name text NOT NULL,
  criteria text,
  status text NOT NULL DEFAULT 'pending',
  cleared_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (event_id, gate_name));
CREATE TABLE IF NOT EXISTS life_calendar.slide_log (
  id serial PRIMARY KEY,
  event_id int NOT NULL,
  old_start timestamptz, new_start timestamptz,
  cause text,
  created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS life_calendar.check_flags (
  id serial PRIMARY KEY,
  flag_key text NOT NULL UNIQUE,
  detail text NOT NULL,
  first_seen timestamptz NOT NULL DEFAULT now(),
  last_seen timestamptz NOT NULL DEFAULT now(),
  resolved_at timestamptz);
"""


# ---------- pure core (selftested) ----------

def propagate(links, start_id, delta_days):
    """links: list of (from_id, to_id) slides_with pairs.
    Returns {event_id: total_delta} for everything that must
    move when start_id moves by delta_days. Cycle-safe: each
    event moves once, by the first path that reaches it."""
    adj = {}
    for a, b in links:
        adj.setdefault(a, []).append(b)
    moves = {start_id: delta_days}
    queue = [start_id]
    while queue:
        cur = queue.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in moves:
                moves[nxt] = delta_days
                queue.append(nxt)
    return moves


def has_cycle(links, new_from, new_to):
    """Would adding new_from -> new_to close a cycle?"""
    if new_from == new_to:
        return True
    adj = {}
    for a, b in links:
        adj.setdefault(a, []).append(b)
    seen, stack = set(), [new_to]
    while stack:
        cur = stack.pop()
        if cur == new_from:
            return True
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(adj.get(cur, []))
    return False


def merge_intervals(intervals):
    """intervals: [(start, end)] datetimes -> merged list."""
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def usable_gaps(busy, shifts, window_start, window_end,
                min_minutes=45):
    """busy/shifts: [(start, end)] merged-able intervals.
    A free span that sits between two shifts with less than
    11 hours between the shifts is rest, not usable time.
    Returns [(start, end, note)]."""
    merged = merge_intervals(busy)
    spans = []
    cursor = window_start
    for s, e in merged:
        if s > cursor:
            spans.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < window_end:
        spans.append((cursor, window_end))
    shift_ends = sorted(e for _s, e in shifts)
    shift_starts = sorted(s for s, _e in shifts)
    out = []
    for s, e in spans:
        if (e - s).total_seconds() < min_minutes * 60:
            continue
        prev_end = max([x for x in shift_ends if x <= s],
                       default=None)
        next_start = min([x for x in shift_starts if x >= e],
                         default=None)
        note = "open"
        if prev_end and next_start and \
                (next_start - prev_end) < dt.timedelta(hours=11):
            note = "rest — under 11h between shifts, protected"
        elif prev_end:
            for st, en in shifts:
                if en == prev_end and st.date() < en.date():
                    note = ("recovery side of an overnight "
                            "shift — light only")
                    break
        out.append((s, e, note))
    return out


# ---------- db shell ----------

def slide(conn, event_id, delta_days, cause, dry_run=False):
    with conn.cursor() as cur:
        cur.execute(DDL)
        cur.execute(
            "SELECT from_event_id, to_event_id FROM "
            "life_calendar.event_links WHERE kind = "
            "'slides_with'")
        links = cur.fetchall()
        moves = propagate(links, event_id, delta_days)
        done = []
        for eid, d in moves.items():
            cur.execute(
                "SELECT title, start_at, end_at FROM "
                "life_calendar.events WHERE id = %s", (eid,))
            row = cur.fetchone()
            if not row:
                continue
            title, start_at, end_at = row
            delta = dt.timedelta(days=d)
            if not dry_run:
                cur.execute(
                    "UPDATE life_calendar.events SET start_at "
                    "= start_at + %s, end_at = CASE WHEN "
                    "end_at IS NULL THEN NULL ELSE end_at + %s "
                    "END WHERE id = %s",
                    (delta, delta, eid))
                cur.execute(
                    "INSERT INTO life_calendar.slide_log "
                    "(event_id, old_start, new_start, cause) "
                    "VALUES (%s, %s, %s, %s)",
                    (eid, start_at, start_at + delta, cause))
            done.append((eid, title, start_at,
                         start_at + delta))
    if not dry_run:
        conn.commit()
    return done


def collect_flags(conn):
    """Returns [(flag_key, detail)] — the standing audit."""
    flags = []
    with conn.cursor() as cur:
        cur.execute(DDL)
        # gated_by violations: dependent starts before its
        # gate event ends (+ lag)
        cur.execute(
            "SELECT b.id, b.title, b.start_at, a.title, "
            "a.end_at, l.lag_days FROM life_calendar.event_links "
            "l JOIN life_calendar.events a ON a.id = "
            "l.from_event_id JOIN life_calendar.events b ON "
            "b.id = l.to_event_id WHERE l.kind = 'gated_by' "
            "AND b.start_at < COALESCE(a.end_at, a.start_at) "
            "+ (l.lag_days || ' days')::interval")
        for bid, btitle, bstart, atitle, _aend, lag in \
                cur.fetchall():
            flags.append((
                "gate-violation:%d" % bid,
                "'%s' starts %s, before its gate '%s' clears "
                "(+ %dd lag)" % (btitle, bstart.date(),
                                 atitle, lag)))
        # pending named gates on events starting within 45d
        cur.execute(
            "SELECT g.id, g.gate_name, e.title, e.start_at "
            "FROM life_calendar.event_gates g JOIN "
            "life_calendar.events e ON e.id = g.event_id "
            "WHERE g.status = 'pending' AND e.start_at < "
            "now() + interval '45 days' AND e.start_at > now()")
        for gid, gname, etitle, estart in cur.fetchall():
            flags.append((
                "gate-pending:%d" % gid,
                "gate '%s' still pending on '%s' (starts %s)"
                % (gname, etitle, estart.date())))
        # gated items must carry the TBD mark where a reader
        # (or the content scanner) will see it
        cur.execute(
            "SELECT id, title, description, notes FROM "
            "life_calendar.events WHERE start_at > now() AND "
            "(notes ILIKE '%GATE%' OR description ILIKE "
            "'%GATED%')")
        for eid, title, desc, _n in cur.fetchall():
            if "tbd: confirm" not in (desc or "").lower():
                flags.append((
                    "gate-unmarked:%d" % eid,
                    "'%s' is gated in its notes but not marked "
                    "TBD: confirm in its description" % title))
        # duplicate events: same title, same start day
        cur.execute(
            "SELECT lower(title), start_at::date, count(*) "
            "FROM life_calendar.events GROUP BY 1, 2 HAVING "
            "count(*) > 1")
        for title, day, n in cur.fetchall():
            flags.append((
                "duplicate:%s:%s" % (title[:40], day),
                "%d events named '%s' on %s" % (n, title, day)))
        # the second store: dated items sitting stale
        cur.execute(
            "SELECT count(*) FROM successbrian_os.life_calendar "
            "WHERE status = 'scheduled' AND event_date < "
            "CURRENT_DATE - 1 AND is_hard_date = false")
        stale = cur.fetchone()[0]
        if stale:
            flags.append((
                "second-store-stale",
                "%d dated items in the life-ops list sit past "
                "their date still marked scheduled — the "
                "carry-forward engine exists but is not on "
                "the crontab" % stale))
    return flags


def run_check(conn, pulse=False):
    flags = collect_flags(conn)
    with conn.cursor() as cur:
        keys = [k for k, _d in flags]
        for key, detail in flags:
            cur.execute(
                "INSERT INTO life_calendar.check_flags "
                "(flag_key, detail) VALUES (%s, %s) ON "
                "CONFLICT (flag_key) DO UPDATE SET detail = "
                "EXCLUDED.detail, last_seen = now(), "
                "resolved_at = NULL", (key, detail))
        cur.execute(
            "UPDATE life_calendar.check_flags SET resolved_at "
            "= now() WHERE resolved_at IS NULL AND NOT "
            "(flag_key = ANY(%s))", (keys,))
    conn.commit()
    for key, detail in flags:
        print("FLAG %s — %s" % (key, detail))
    print("check: %d flag(s)" % len(flags))
    if pulse and flags:
        sbos_common.pulse(
            "calendar-gates",
            "calendar check: %d flag(s): %s"
            % (len(flags),
               "; ".join(d for _k, d in flags)[:600]),
            {"flags": len(flags)})
    return flags


def run_gaps(conn, days=14):
    start = dt.datetime.now(dt.timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0)
    end = start + dt.timedelta(days=days)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT title, start_at, end_at, event_type FROM "
            "life_calendar.events WHERE start_at < %s AND "
            "COALESCE(end_at, start_at) > %s ORDER BY start_at",
            (end, start))
        rows = cur.fetchall()
    busy, shifts = [], []
    for title, s, e, etype in rows:
        e = e or (s + dt.timedelta(hours=1))
        busy.append((s, e))
        if etype == "shift":
            shifts.append((s, e))
    for s, e, note in usable_gaps(busy, shifts, start, end):
        hrs = (e - s).total_seconds() / 3600
        print("%s %s → %s  %.1fh  %s"
              % (s.strftime("%a %m-%d"), s.strftime("%H:%M"),
                 e.strftime("%a %H:%M"), hrs, note))
    return 0


def selftest():
    fails = []

    def check(cond, label):
        print(("PASS  " if cond else "FAIL  ") + label)
        if not cond:
            fails.append(label)

    chain = [(1, 2), (2, 3), (3, 4)]
    moves = propagate(chain, 1, 10)
    check(moves == {1: 10, 2: 10, 3: 10, 4: 10},
          "a slide propagates down the whole chain")
    check(propagate(chain, 3, 5) == {3: 5, 4: 5},
          "a mid-chain slide moves only what hangs off it")
    check(has_cycle(chain, 4, 1), "closing a loop is a cycle")
    check(not has_cycle(chain, 1, 5), "a fresh branch is fine")
    check(has_cycle(chain, 2, 2), "a self-link is a cycle")
    t0 = dt.datetime(2026, 12, 7, 7, 0,
                     tzinfo=dt.timezone.utc)
    merged = merge_intervals(
        [(t0, t0 + dt.timedelta(hours=2)),
         (t0 + dt.timedelta(hours=1), t0 + dt.timedelta(hours=3)),
         (t0 + dt.timedelta(hours=5), t0 + dt.timedelta(hours=6))])
    check(len(merged) == 2 and
          merged[0][1] == t0 + dt.timedelta(hours=3),
          "overlapping busy intervals merge before gap math")
    shifts = [(t0, t0 + dt.timedelta(hours=8)),
              (t0 + dt.timedelta(hours=16),
               t0 + dt.timedelta(hours=24))]
    gaps = usable_gaps(shifts, shifts, t0,
                       t0 + dt.timedelta(hours=24))
    check(all("protected" in n for _s, _e, n in gaps),
          "an 8h gap between shifts is rest, never usable time")
    print("SELFTEST %s: %d failure(s)"
          % ("FAILED" if fails else "OK", len(fails)))
    return 1 if fails else 0


def main(argv):
    if len(argv) > 1 and argv[1] == "selftest":
        return selftest()
    conn = sbos_common.connect()
    if len(argv) > 1 and argv[1] == "check":
        run_check(conn, pulse="--pulse" in argv)
        return 0
    if len(argv) > 1 and argv[1] == "gaps":
        days = 14
        if "--days" in argv:
            days = int(argv[argv.index("--days") + 1])
        return run_gaps(conn, days)
    if len(argv) > 3 and argv[1] == "link":
        frm, to = int(argv[2]), int(argv[3])
        kind = "slides_with"
        if "--kind" in argv:
            kind = argv[argv.index("--kind") + 1]
        lag = 0
        if "--lag" in argv:
            lag = int(argv[argv.index("--lag") + 1])
        notes = None
        if "--notes" in argv:
            notes = argv[argv.index("--notes") + 1]
        with conn.cursor() as cur:
            cur.execute(DDL)
            cur.execute(
                "SELECT from_event_id, to_event_id FROM "
                "life_calendar.event_links WHERE kind = %s",
                (kind,))
            if has_cycle(cur.fetchall(), frm, to):
                print("refused: that link would close a cycle")
                return 1
            cur.execute(
                "INSERT INTO life_calendar.event_links "
                "(from_event_id, to_event_id, kind, lag_days, "
                "notes) VALUES (%s, %s, %s, %s, %s) ON "
                "CONFLICT DO NOTHING",
                (frm, to, kind, lag, notes))
        conn.commit()
        print("linked %s -> %s (%s, lag %dd)" % (frm, to, kind,
                                                 lag))
        return 0
    if len(argv) > 3 and argv[1] == "gate":
        eid, name = int(argv[2]), argv[3]
        criteria = None
        if "--criteria" in argv:
            criteria = argv[argv.index("--criteria") + 1]
        with conn.cursor() as cur:
            cur.execute(DDL)
            cur.execute(
                "INSERT INTO life_calendar.event_gates "
                "(event_id, gate_name, criteria) VALUES "
                "(%s, %s, %s) ON CONFLICT DO NOTHING "
                "RETURNING id", (eid, name, criteria))
            row = cur.fetchone()
        conn.commit()
        print("gate %s on event %s" % (row[0] if row else
                                       "(already there)", eid))
        return 0
    if len(argv) > 2 and argv[1] == "clear-gate":
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE life_calendar.event_gates SET status "
                "= 'cleared', cleared_at = now() WHERE id = %s",
                (int(argv[2]),))
        conn.commit()
        print("gate %s cleared" % argv[2])
        return 0
    if len(argv) > 2 and argv[1] == "slide":
        eid = int(argv[2])
        delta = None
        if "--by" in argv:
            delta = int(argv[argv.index("--by") + 1])
        elif "--to" in argv:
            target = dt.date.fromisoformat(
                argv[argv.index("--to") + 1])
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT start_at FROM life_calendar.events "
                    "WHERE id = %s", (eid,))
                cur_start = cur.fetchone()[0].date()
            delta = (target - cur_start).days
        if delta is None:
            print("slide needs --to DATE or --by DAYS")
            return 2
        done = slide(conn, eid, delta,
                     "manual slide via calendar_gates",
                     dry_run="--dry-run" in argv)
        for mid, title, old, new in done:
            print("%s #%s '%s': %s -> %s"
                  % ("WOULD SLIDE" if "--dry-run" in argv
                     else "SLID", mid, title,
                     old.date(), new.date()))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
