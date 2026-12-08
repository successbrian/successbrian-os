#!/usr/bin/env python3
"""Calendar unresolved questions — SuccessBrian OS.

Brian's ruling (2026-12-07): the calendar must handle open-ended
thoughts that still need resolution. An event can be real and dated
while a question hanging off it is still undecided — where Brian
stays, which laptops travel, which of several branches happens.
Before this tool, such questions lived only as notes TEXT on the
event: no machinery read them, surfaced them, or carried them.

The law this code runs:
  - An UNRESOLVED question is a first-class record attached to a
    life_calendar event, with a named owner (default 'Brian') and
    named alternative BRANCHES (A/B/C/...), each carrying its own
    needs/consequences. Exactly one branch may be chosen — at
    resolution, by Brian.
  - The QUESTION is what carries, never the event: nothing here
    moves, resolves, expires, or replans an event automatically.
    No auto-expiry, no auto-release (the venue-hold world's expiry
    deletes; Brian's cannot-forget law forbids that here). A
    question leaves the open list only by Brian's recorded act:
    resolve (choose a branch, with a note) or cancel.
  - Surfacing is tickler-style: an open question is flagged when
    its decide_by date has arrived/passed, when its event is
    within 7 days, or when its event date has passed with the
    question still open. Flags go into life_calendar.check_flags
    (flag_key 'unresolved:<question_id>') — the table
    calendar_gates.py already writes and the loop auditor ages —
    never into a silent log file.
  - Resolution writes back onto the event: a dated line is
    appended to the event's notes in life_calendar.events, so
    the decided outcome lives where the event lives.

NOT built, by design (Spencer's determination, 2026-12-07):
RSVP/maybe, propose-a-time, ranked competing holds/challenges,
auto-expiry/release, and any separate someday/maybe list away
from the calendar.

Usage:
  unresolved.py add --event ID --question TEXT
                    [--owner NAME] [--decide-by YYYY-MM-DD]
                    [--branch "LABEL|TITLE|NEEDS"]...
  unresolved.py list [--all]     open questions (all, with --all)
  unresolved.py resolve --id N --branch LABEL --note TEXT
  unresolved.py cancel --id N --note TEXT
  unresolved.py check            report; writes/resolves check_flags
  unresolved.py selftest         offline checks of the logic

Idempotency: adding the same question text to the same event
twice returns the existing row; branches are UNIQUE(question_id,
label); check_flags upserts by flag_key, so re-running check
never duplicates a flag.
"""

import argparse
import os
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sbos_common  # noqa: E402

CHI = ZoneInfo("America/Chicago")
DB = "ecosystem_central"
SURFACE_WINDOW_DAYS = 7

DDL = """
CREATE TABLE IF NOT EXISTS life_calendar.unresolved_questions (
    id               serial PRIMARY KEY,
    event_id         integer NOT NULL REFERENCES life_calendar.events(id),
    question         text NOT NULL,
    owner            text NOT NULL DEFAULT 'Brian',
    status           text NOT NULL DEFAULT 'open',
    decide_by        date,
    created_at       timestamptz DEFAULT now(),
    resolved_at      timestamptz,
    resolution       text,
    chosen_branch_id integer
);
CREATE TABLE IF NOT EXISTS life_calendar.unresolved_branches (
    id         serial PRIMARY KEY,
    question_id integer NOT NULL
        REFERENCES life_calendar.unresolved_questions(id),
    label      text NOT NULL,
    title      text NOT NULL,
    needs      text,
    sort       integer DEFAULT 0,
    is_chosen  boolean NOT NULL DEFAULT false,
    created_at timestamptz DEFAULT now(),
    UNIQUE (question_id, label)
);
CREATE TABLE IF NOT EXISTS life_calendar.check_flags (
    id serial PRIMARY KEY,
    flag_key text NOT NULL UNIQUE,
    detail text NOT NULL,
    first_seen timestamptz NOT NULL DEFAULT now(),
    last_seen timestamptz NOT NULL DEFAULT now(),
    resolved_at timestamptz);
"""


def today_chicago():
    return datetime.now(CHI).date()


def local_date(dt):
    return dt.astimezone(CHI).date()


# ---------- pure core (selftested) ----------

def should_surface(status, decide_by, event_date, today):
    """Tickler rule: an OPEN question surfaces when its decide_by
    has arrived, when its event is within the surface window, or
    when its event date has passed with the question still open.
    Resolved/cancelled questions never surface. The event itself
    is never moved by this — only the question is flagged."""
    if (status or "").strip().lower() != "open":
        return False
    if decide_by is not None and decide_by <= today:
        return True
    if event_date is not None:
        if event_date <= today:
            return True
        if event_date - today <= timedelta(days=SURFACE_WINDOW_DAYS):
            return True
    return False


def parse_branch(spec):
    """'LABEL|TITLE|NEEDS' -> (label, title, needs-or-None)."""
    parts = spec.split("|", 2)
    if len(parts) < 2:
        raise ValueError(
            "branch must be 'LABEL|TITLE|NEEDS': %r" % spec)
    label, title = parts[0].strip(), parts[1].strip()
    needs = parts[2].strip() if len(parts) > 2 else None
    if not label or not title:
        raise ValueError("branch label and title are required: %r" % spec)
    return label, title, needs or None


def flag_key(question_id):
    return "unresolved:%d" % question_id


# ---------- db helpers ----------

def ensure_tables():
    sbos_common.pg_exec(DDL, user="postgres", dbname=DB)


def fetch_questions(all_=False):
    where = "" if all_ else "WHERE q.status = 'open'"
    return sbos_common.pg_rows(
        """
        SELECT q.id, q.event_id, e.title, e.start_at, q.question,
               q.owner, q.status, q.decide_by, q.resolution,
               q.chosen_branch_id
        FROM life_calendar.unresolved_questions q
        JOIN life_calendar.events e ON e.id = q.event_id
        %s
        ORDER BY q.id
        """ % where, user="postgres", dbname=DB)


def fetch_branches(question_id):
    return sbos_common.pg_rows(
        """
        SELECT id, label, title, needs, is_chosen
        FROM life_calendar.unresolved_branches
        WHERE question_id = %s ORDER BY sort, id
        """, (question_id,), user="postgres", dbname=DB)


# ---------- commands ----------

def cmd_add(args):
    ensure_tables()
    ev = sbos_common.pg_one(
        "SELECT title FROM life_calendar.events WHERE id = %s",
        (args.event,), user="postgres", dbname=DB)
    if ev is None:
        print("ERROR: no life_calendar event #%d" % args.event)
        return 1
    existing = sbos_common.pg_one(
        "SELECT id FROM life_calendar.unresolved_questions "
        "WHERE event_id = %s AND question = %s",
        (args.event, args.question), user="postgres", dbname=DB)
    if existing is not None:
        print("ALREADY EXISTS: question #%d on event #%d (%s) — "
              "not duplicated" % (existing, args.event, ev))
        return 0
    branches = [parse_branch(b) for b in (args.branch or [])]
    conn = sbos_common.connect(user="postgres", dbname=DB)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO life_calendar.unresolved_questions
                (event_id, question, owner, decide_by)
            VALUES (%s, %s, %s, %s) RETURNING id
            """,
            (args.event, args.question, args.owner or "Brian",
             args.decide_by))
        qid = cur.fetchone()[0]
        for i, (label, title, needs) in enumerate(branches):
            cur.execute(
                """
                INSERT INTO life_calendar.unresolved_branches
                    (question_id, label, title, needs, sort)
                VALUES (%s, %s, %s, %s, %s)
                """, (qid, label, title, needs, i))
        conn.commit()
    finally:
        conn.close()
    print("ADDED question #%d on event #%d (%s): %s"
          % (qid, args.event, ev, args.question))
    for label, title, needs in branches:
        print("  branch %s: %s%s"
              % (label, title, (" — " + needs) if needs else ""))
    return 0


def fmt_question(row):
    (qid, event_id, etitle, start_at, question, owner, status,
     decide_by, resolution, chosen) = row
    d = local_date(start_at).isoformat() if start_at else "?"
    head = (f"#{qid} [{status}] event #{event_id} "
            f"'{etitle}' ({d}) — owner: {owner}")
    if decide_by:
        head += f" — decide by {decide_by.isoformat()}"
    lines = [head, f"    Q: {question}"]
    for bid, label, title, needs, is_chosen in fetch_branches(qid):
        mark = "  [CHOSEN]" if is_chosen else ""
        lines.append(f"    {label}: {title}{mark}")
        if needs:
            lines.append(f"       needs: {needs}")
    if resolution:
        lines.append(f"    resolution: {resolution}")
    return "\n".join(lines)


def cmd_list(args):
    ensure_tables()
    rows = fetch_questions(all_=args.all)
    print(f"{'All' if args.all else 'Open'} unresolved questions: "
          f"{len(rows)}")
    for row in rows:
        print(fmt_question(row))
    return 0


def _close_question(args, new_status, branch_label=None):
    """Shared resolve/cancel path, one transaction: question row,
    branch choice, the write-back line on the event's notes, and
    the check_flag resolution all land together or not at all."""
    ensure_tables()
    conn = sbos_common.connect(user="postgres", dbname=DB)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT event_id, status FROM "
            "life_calendar.unresolved_questions WHERE id = %s",
            (args.id,))
        row = cur.fetchone()
        if not row:
            print("ERROR: no question #%d" % args.id)
            return 1
        event_id, status = row
        if status != "open":
            print("ERROR: question #%d is already %s" % (args.id, status))
            return 1
        branch_id = None
        branch_desc = ""
        if branch_label is not None:
            cur.execute(
                "SELECT id, title FROM "
                "life_calendar.unresolved_branches "
                "WHERE question_id = %s AND label = %s",
                (args.id, branch_label))
            brow = cur.fetchone()
            if not brow:
                print("ERROR: question #%d has no branch %r"
                      % (args.id, branch_label))
                return 1
            branch_id, btitle = brow
            branch_desc = f" — chose {branch_label}: {btitle}"
            cur.execute(
                "UPDATE life_calendar.unresolved_branches "
                "SET is_chosen = false WHERE question_id = %s",
                (args.id,))
            cur.execute(
                "UPDATE life_calendar.unresolved_branches "
                "SET is_chosen = true WHERE id = %s", (branch_id,))
        today = today_chicago().isoformat()
        verb = "RESOLVED" if new_status == "resolved" else "CANCELLED"
        stamp = (f"[unresolved {today}: {verb}{branch_desc}. "
                 f"{args.note}]")
        cur.execute(
            """
            UPDATE life_calendar.unresolved_questions
            SET status = %s, resolved_at = now(), resolution = %s,
                chosen_branch_id = %s
            WHERE id = %s
            """, (new_status, args.note, branch_id, args.id))
        cur.execute(
            """
            UPDATE life_calendar.events
            SET notes = CASE WHEN notes IS NULL OR notes = ''
                             THEN %s ELSE notes || E'\n' || %s END
            WHERE id = %s
            """, (stamp, stamp, event_id))
        cur.execute(
            "UPDATE life_calendar.check_flags SET resolved_at = now() "
            "WHERE flag_key = %s AND resolved_at IS NULL",
            (flag_key(args.id),))
        conn.commit()
    finally:
        conn.close()
    print(f"{verb}: question #{args.id}{branch_desc} — {args.note}")
    return 0


def cmd_resolve(args):
    return _close_question(args, "resolved", branch_label=args.branch)


def cmd_cancel(args):
    return _close_question(args, "cancelled")


def cmd_check(args):
    ensure_tables()
    today = today_chicago()
    rows = sbos_common.pg_rows(
        """
        SELECT q.id, q.question, q.owner, q.decide_by, e.title,
               e.start_at
        FROM life_calendar.unresolved_questions q
        JOIN life_calendar.events e ON e.id = q.event_id
        WHERE q.status = 'open'
        ORDER BY q.id
        """, user="postgres", dbname=DB)
    surfaced = {}
    open_n = 0
    for qid, question, owner, decide_by, etitle, start_at in rows:
        open_n += 1
        edate = local_date(start_at) if start_at else None
        if not should_surface("open", decide_by, edate, today):
            continue
        reasons = []
        if decide_by is not None and decide_by <= today:
            reasons.append(f"decide_by {decide_by.isoformat()} reached")
        if edate is not None and edate <= today:
            reasons.append(f"event date {edate.isoformat()} has "
                           f"arrived/passed with the question open")
        elif edate is not None:
            reasons.append(f"event '{etitle}' is on "
                           f"{edate.isoformat()} (within "
                           f"{SURFACE_WINDOW_DAYS} days)")
        surfaced[flag_key(qid)] = (
            f"unresolved question #{qid} on '{etitle}' "
            f"({edate.isoformat() if edate else '?'}), owner "
            f"{owner}: {question} [{'; '.join(reasons)}]")
    conn = sbos_common.connect(user="postgres", dbname=DB)
    try:
        cur = conn.cursor()
        for key, detail in surfaced.items():
            cur.execute(
                "INSERT INTO life_calendar.check_flags "
                "(flag_key, detail) VALUES (%s, %s) ON "
                "CONFLICT (flag_key) DO UPDATE SET detail "
                "= EXCLUDED.detail, last_seen = now(), "
                "resolved_at = NULL", (key, detail))
        # resolve ONLY this tool's flags that no longer surface
        # (resolved/cancelled questions, or not yet due) — other
        # tools' flags (calendar_gates etc.) are never touched.
        cur.execute(
            "SELECT flag_key FROM life_calendar.check_flags "
            "WHERE flag_key LIKE 'unresolved:%' "
            "AND resolved_at IS NULL")
        for (key,) in cur.fetchall():
            if key not in surfaced:
                cur.execute(
                    "UPDATE life_calendar.check_flags "
                    "SET resolved_at = now() WHERE flag_key = %s",
                    (key,))
        conn.commit()
    finally:
        conn.close()
    for key in sorted(surfaced):
        print(f"FLAG {key} — {surfaced[key]}")
    print(f"check: {open_n} open question(s), "
          f"{len(surfaced)} surfaced")
    return 0


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS" if cond else "FAIL"), name)
        ok = ok and cond

    from datetime import date
    today = date(2026, 12, 7)
    check("decide_by reached surfaces",
          should_surface("open", date(2026, 12, 7), date(2027, 6, 1),
                         today))
    check("decide_by past surfaces",
          should_surface("open", date(2026, 12, 1), date(2027, 6, 1),
                         today))
    check("event today surfaces",
          should_surface("open", None, date(2026, 12, 7), today))
    check("event passed, still open, surfaces (question carries)",
          should_surface("open", None, date(2026, 11, 30), today))
    check("event within 7 days surfaces",
          should_surface("open", None, date(2026, 12, 14), today))
    check("event in 8 days, decide_by future: quiet",
          not should_surface("open", date(2027, 1, 1),
                             date(2026, 12, 15), today))
    check("no dates at all: quiet",
          not should_surface("open", None, None, today))
    check("resolved never surfaces",
          not should_surface("resolved", date(2026, 1, 1),
                             date(2026, 1, 1), today))
    check("cancelled never surfaces",
          not should_surface("cancelled", date(2026, 1, 1),
                             date(2026, 1, 1), today))
    lab, tit, needs = parse_branch("A|Stay Fri night only|Take Crew 2 laptop")
    check("branch parse full",
          (lab, tit, needs) == ("A", "Stay Fri night only",
                                "Take Crew 2 laptop"))
    lab, tit, needs = parse_branch("C|Not staying over")
    check("branch parse without needs",
          (lab, tit, needs) == ("C", "Not staying over", None))
    lab, tit, needs = parse_branch("B|Title|needs | with pipe")
    check("branch needs may contain a pipe",
          needs == "needs | with pipe")
    try:
        parse_branch("no-separator")
        bad = False
    except ValueError:
        bad = True
    check("branch parse rejects missing title", bad)
    check("flag key shape", flag_key(42) == "unresolved:42")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv):
    ap = argparse.ArgumentParser(prog="unresolved.py")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("--event", type=int, required=True)
    a.add_argument("--question", required=True)
    a.add_argument("--owner", default="Brian")
    a.add_argument("--decide-by", dest="decide_by",
                   type=lambda s: datetime.strptime(s, "%Y-%m-%d").date(),
                   default=None)
    a.add_argument("--branch", action="append", default=[])
    a.set_defaults(fn=cmd_add)

    li = sub.add_parser("list")
    li.add_argument("--all", action="store_true")
    li.set_defaults(fn=cmd_list)

    r = sub.add_parser("resolve")
    r.add_argument("--id", type=int, required=True)
    r.add_argument("--branch", required=True)
    r.add_argument("--note", required=True)
    r.set_defaults(fn=cmd_resolve)

    c = sub.add_parser("cancel")
    c.add_argument("--id", type=int, required=True)
    c.add_argument("--note", required=True)
    c.set_defaults(fn=cmd_cancel)

    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("selftest").set_defaults(
        fn=lambda _args: selftest())

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
