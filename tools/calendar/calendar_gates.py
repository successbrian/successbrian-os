#!/usr/bin/env python3
"""calendar_gates.py — calendar gates, slides, checks, gaps.

Brian's direction (2026-12-04): the calendar must FUNCTION —
it checks itself, things slide and update when what they
hang off moves, and things sit in their right places. The
gates doctrine (funding -> 60-day notice -> move -> the
Philippines trip) was written in notes for months; this is
the code that runs it.

Brian's refinement (2026-12-04, later the same morning):
dates come in KINDS, and the system treats them differently.
  - FIRM (events.is_firm): the date cannot move — a
    convention's dates, a deadline, a booking window. Work
    is planned BACKWARD from a firm date and has to hit;
    a slide that reaches a firm event stops there and
    raises a collision flag instead of moving it.
  - GATED: the item must NOT be done before its gate
    clears — not unimportant, forbidden-early by Brian's
    choice (the Philippines trip before the move). Gated
    items slide with their gate and get no prep and no
    early work; a prep checklist on a gated event is a
    checker flag.
  - Ordinary: slides and carries as life requires.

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
import re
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

def propagate(links, start_id, delta_days, firm=frozenset()):
    """links: list of (from_id, to_id) slides_with pairs.
    Returns (moves, blocked): moves = {event_id: delta} for
    everything that must move when start_id moves; blocked =
    firm events the slide reached but must not move (the
    chain collides with a fixed date — a human decides).
    Cycle-safe: each event moves once, first path wins."""
    adj = {}
    for a, b in links:
        adj.setdefault(a, []).append(b)
    moves = {start_id: delta_days}
    blocked = []
    queue = [start_id]
    while queue:
        cur = queue.pop(0)
        for nxt in adj.get(cur, []):
            if nxt in moves or nxt in blocked:
                continue
            if nxt in firm:
                blocked.append(nxt)
                continue
            moves[nxt] = delta_days
            queue.append(nxt)
    return moves, blocked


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


TASK_TITLE_RE = re.compile(
    r"^(check|book|buy|call|pay|renew|order|reserve|confirm|"
    r"remind|pick up|schedule|submit|file|print)\b", re.I)


def find_conflicts(events):
    """events: [(id, title, start, end, etype, all_day)] ->
    conflict strings. The prevention pass (Brian 2026-12-04:
    systems research the record and stop issues before they
    happen):
      - a TIMED non-shift event sitting inside a shift is a
        double-booking against work;
      - two timed non-shift events overlapping is a
        double-booking, UNLESS one contains the other and
        they share a name stem (a convention and its own
        sub-events are one complex, not a conflict), or one
        of them is a task pinned to the day (a 'Book ...' /
        'Check ...' item does not occupy the day);
      - a 'travel day' event that touches no multi-day event
        is an orphan satellite — a piece in the wrong place.
    ALL-DAY events never conflict: they are markers on a
    date (a holiday, a release day, an appointment whose
    hour is not recorded), not bookings of hours. The first
    live run flagged 19 of them as 'conflicts' — a warning
    that cries wolf on markers teaches the user to ignore
    warnings, which is worse than no warning.
    """
    out = []
    timed = [e for e in events if not e[5]]
    shifts = [e for e in timed if e[4] == "shift"]
    others = [e for e in timed if e[4] != "shift"]
    # Only PRESENCE events can conflict with a shift: an
    # appointment, a meeting, anything with a location —
    # something that needs Brian somewhere. A TV episode's
    # air time inside a shift is not a double-booking; the
    # second live run flagged two Survivor episodes, and a
    # warning that flags television teaches ignoring.
    for eid, title, s, e, _t, _ad, presence in others:
        if not presence:
            continue
        for _sid, stitle, ss, se, _st, _sad, _sp in shifts:
            if s < se and ss < e:
                out.append(
                    "'%s' (%s) overlaps a work shift (%s)"
                    % (title, s.date(), stitle))
                break
    for i, (aid, atitle, a_s, a_e, _at, _aad, _ap) in             enumerate(others):
        for bid, btitle, b_s, b_e, _bt, _bad, _bp in others[i + 1:]:
            if a_s < b_e and b_s < a_e:
                contained = (a_s <= b_s and b_e <= a_e) or \
                            (b_s <= a_e and a_e <= b_e)
                same_complex = atitle[:12].lower() == \
                    btitle[:12].lower()
                if contained and same_complex:
                    continue
                if TASK_TITLE_RE.match(atitle.strip()) or \
                        TASK_TITLE_RE.match(btitle.strip()):
                    continue
                out.append(
                    "'%s' and '%s' overlap (%s / %s)"
                    % (atitle, btitle, a_s.date(), b_s.date()))
    multi = [(s.date(), e.date())
             for _i, _t, s, e, _ty, _ad, _p in events
             if e and (e.date() - s.date()).days >= 1]
    for eid, title, s, e, _t, _ad, _p in others:
        if "travel day" in title.lower():
            near = any(abs((s.date() - ms).days) <= 1 or
                       abs((s.date() - me).days) <= 1
                       for ms, me in multi)
            if not near:
                out.append(
                    "'%s' (%s) is a travel day that touches "
                    "no multi-day event — an orphan"
                    % (title, s.date()))
    return out


# ---------- pile-up assessment (pure, selftested) ----------

def assess_pileup(firm_start, today, prep_dues, pred_ends,
                  other_firm_starts):
    """Everything that must land BEFORE a firm date can
    stack up in front of it. Three failure shapes, each
    measurable (Brian 2026-12-04: warning mechanisms if too
    many pile-ups stack in front of a must-hit event):
      slippage    — planned items already past due while
                    the firm date approaches;
      convergence — must-finish items from 2+ different
                    sources landing in the same final week;
      buffer loss — a predecessor finishes with under 2
                    days to spare before the firm start.
    A healthy front (a prep plan unfolding on schedule, one
    source in the final week) warns about NOTHING — a
    warning that fires on the designed shape is noise.
    Returns a list of warning strings."""
    warnings = []
    final7 = [d for d in prep_dues
              if firm_start - dt.timedelta(days=7) <= d
              <= firm_start]
    overdue = [d for d in prep_dues if d < today]
    if overdue and (firm_start - today).days <= 45:
        warnings.append(
            "%d planned item(s) already past due in front "
            "of it" % len(overdue))
    sources = set()
    if final7:
        sources.add("prep")
    if any(firm_start - dt.timedelta(days=7) <= d <= firm_start
           for d in pred_ends):
        sources.add("predecessor")
    if other_firm_starts:
        sources.add("other firm dates")
    total_final7 = len(final7) + len(
        [d for d in pred_ends
         if firm_start - dt.timedelta(days=7) <= d
         <= firm_start]) + len(other_firm_starts)
    if total_final7 >= 3 and len(sources) >= 2:
        warnings.append(
            "%d must-finish items from %s land in its final "
            "week" % (total_final7, " + ".join(sorted(sources))))
    for d in pred_ends:
        buffer_days = (firm_start - d).days
        if 0 <= buffer_days < 2:
            warnings.append(
                "a predecessor finishes %dd before it — the "
                "buffer is gone" % buffer_days)
    return warnings


# ---------- db shell ----------

def slide(conn, event_id, delta_days, cause, dry_run=False,
          force=False):
    with conn.cursor() as cur:
        cur.execute(DDL)
        cur.execute(
            "SELECT is_firm, title FROM life_calendar.events "
            "WHERE id = %s", (event_id,))
        row = cur.fetchone()
        if row and row[0] and not force:
            print("REFUSED: '%s' is a FIRM date (%s). A firm "
                  "date does not slide; plan around it, or "
                  "re-run with --force if Brian has ruled the "
                  "date itself changed."
                  % (row[1], event_id))
            return []
        cur.execute(
            "SELECT from_event_id, to_event_id FROM "
            "life_calendar.event_links WHERE kind = "
            "'slides_with'")
        links = cur.fetchall()
        cur.execute(
            "SELECT id FROM life_calendar.events WHERE "
            "is_firm")
        firm = {r[0] for r in cur.fetchall()}
        moves, blocked = propagate(links, event_id, delta_days,
                                   firm)
        for bid in blocked:
            cur.execute(
                "SELECT title FROM life_calendar.events "
                "WHERE id = %s", (bid,))
            btitle = cur.fetchone()[0]
            print("COLLISION: the slide reaches '%s' (#%s), "
                  "a FIRM date — it does not move. The chain "
                  "cannot all fit; a human decides."
                  % (btitle, bid))
            if not dry_run:
                cur.execute(
                    "INSERT INTO life_calendar.check_flags "
                    "(flag_key, detail) VALUES (%s, %s) ON "
                    "CONFLICT (flag_key) DO UPDATE SET detail "
                    "= EXCLUDED.detail, last_seen = now(), "
                    "resolved_at = NULL",
                    ("slide-blocked:%d" % bid,
                     "a slide reached '%s' (#%d), a firm date "
                     "that cannot move — the chain collides "
                     "there" % (btitle, bid)))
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
        # a firm date that is also gated is a contradiction:
        # it cannot move, yet it may not be ready — surface it
        cur.execute(
            "SELECT e.id, e.title FROM life_calendar.events e "
            "WHERE e.is_firm AND e.start_at > now() AND EXISTS "
            "(SELECT 1 FROM life_calendar.event_gates g WHERE "
            "g.event_id = e.id AND g.status = 'pending')")
        for eid, title in cur.fetchall():
            flags.append((
                "firm-but-gated:%d" % eid,
                "'%s' is a FIRM date with a gate still pending "
                "— it cannot slide, so the gate has to clear "
                "in time or the date is missed" % title))
        # prep built for a gated event = work started early
        # on something Brian said must wait for its gate
        cur.execute(
            "SELECT c.id, e.title FROM "
            "successbrian_os.prep_checklists c JOIN "
            "life_calendar.events e ON e.id = c.event_id "
            "WHERE c.status = 'open' AND (EXISTS (SELECT 1 "
            "FROM life_calendar.event_gates g WHERE g.event_id "
            "= e.id AND g.status = 'pending') OR EXISTS "
            "(SELECT 1 FROM life_calendar.event_links l WHERE "
            "l.to_event_id = e.id AND l.kind = 'gated_by'))")
        for cid, title in cur.fetchall():
            flags.append((
                "prep-on-gated:%d" % cid,
                "prep checklist #%d exists for '%s', which is "
                "gated — gated work gets no prep until its "
                "gate clears" % (cid, title)))
        # a firm multi-day event coming up with no plan
        cur.execute(
            "SELECT e.id, e.title, e.start_at FROM "
            "life_calendar.events e WHERE e.is_firm AND "
            "e.end_at IS NOT NULL AND e.end_at::date > "
            "e.start_at::date AND e.start_at > now() AND "
            "e.start_at < now() + interval '60 days' AND NOT "
            "EXISTS (SELECT 1 FROM "
            "successbrian_os.prep_checklists c WHERE "
            "c.event_id = e.id)")
        for eid, title, estart in cur.fetchall():
            flags.append((
                "firm-no-plan:%d" % eid,
                "'%s' is a firm date starting %s with no prep "
                "checklist — firm dates are planned backward, "
                "or they are missed" % (title, estart.date())))
        # pile-ups in front of firm (must-hit) dates
        cur.execute(
            "SELECT id, title, start_at FROM "
            "life_calendar.events WHERE is_firm AND "
            "start_at > now() AND start_at < now() + "
            "interval '90 days'")
        for fid, ftitle, fstart in cur.fetchall():
            fday = fstart.date()
            cur.execute(
                "SELECT i.due_date FROM "
                "successbrian_os.prep_items i JOIN "
                "successbrian_os.prep_checklists c ON c.id = "
                "i.checklist_id WHERE c.event_id = %s AND "
                "c.status = 'open' AND NOT i.done",
                (fid,))
            prep_dues = [r[0] for r in cur.fetchall()]
            cur.execute(
                "SELECT COALESCE(a.end_at, a.start_at) "
                "FROM life_calendar.event_links l JOIN "
                "life_calendar.events a ON a.id = "
                "l.from_event_id WHERE l.to_event_id = %s "
                "AND l.kind = 'gated_by'", (fid,))
            pred_ends = [r[0].date() for r in cur.fetchall()]
            cur.execute(
                "SELECT start_at FROM life_calendar.events "
                "WHERE is_firm AND id <> %s AND start_at >= "
                "%s - interval '7 days' AND start_at < %s "
                "AND title NOT ILIKE %s",
                (fid, fstart, fstart, ftitle[:12] + "%"))
            other_firm = [r[0].date() for r in cur.fetchall()]
            warns = assess_pileup(fday, dt.date.today(),
                                  prep_dues, pred_ends,
                                  other_firm)
            if warns:
                flags.append((
                    "pileup:%d" % fid,
                    "pile-up in front of firm date '%s' (%s): "
                    "%s" % (ftitle, fday, "; ".join(warns))))
        # prevention pass: conflicts, orphans, cleared
        # gates never unlocked, placeholders aging unexplained
        cur.execute(
            "SELECT id, title, start_at, COALESCE(end_at, "
            "start_at + interval '1 hour'), event_type, "
            "all_day, (event_type IN ('appointment', "
            "'meeting') OR (location IS NOT NULL AND "
            "location <> '')) FROM life_calendar.events "
            "WHERE start_at > now() - interval '1 day' AND "
            "start_at < now() + interval '120 days' ORDER BY "
            "start_at")
        evs = cur.fetchall()
        for i, conflict in enumerate(find_conflicts(evs)):
            flags.append(("conflict:%d:%s"
                          % (i, conflict[:24]), conflict))
        cur.execute(
            "SELECT b.id, b.title, a.title FROM "
            "life_calendar.event_links l JOIN "
            "life_calendar.events a ON a.id = l.from_event_id "
            "JOIN life_calendar.events b ON b.id = "
            "l.to_event_id WHERE l.kind = 'gated_by' AND "
            "COALESCE(a.end_at, a.start_at) < now() AND "
            "(b.description ILIKE '%TBD: confirm%' OR "
            "b.notes ILIKE '%GATE%')")
        for bid, btitle, atitle in cur.fetchall():
            flags.append((
                "gate-may-have-cleared:%d" % bid,
                "'%s' is still parked as gated, but its gate "
                "event '%s' has ended — the system cannot "
                "tell whether the gate itself cleared; that "
                "is Brian's to confirm" % (btitle, atitle)))
        cur.execute(
            "SELECT e.id, e.title FROM life_calendar.events e "
            "WHERE e.description ILIKE '%TBD: confirm%' AND "
            "e.created_at < now() - interval '60 days' AND "
            "NOT EXISTS (SELECT 1 FROM "
            "life_calendar.event_links l WHERE l.to_event_id "
            "= e.id AND l.kind = 'gated_by')")
        for eid, title in cur.fetchall():
            flags.append((
                "placeholder-aging:%d" % eid,
                "'%s' has sat as an unconfirmed placeholder "
                "for 60+ days with no gate explaining it — "
                "still real?" % title))
        cur.execute(
            "SELECT e.id, e.title, e.start_at FROM "
            "life_calendar.events e WHERE e.is_firm AND "
            "(e.end_at IS NULL OR e.end_at::date = "
            "e.start_at::date) AND e.start_at > now() AND "
            "e.start_at < now() + interval '30 days'")
        for eid, title, estart in cur.fetchall():
            if TASK_TITLE_RE.match(title.strip()):
                continue  # the item IS the task; a task
                # needs no preparation aimed at it
            cur.execute(
                "SELECT count(*) FROM "
                "successbrian_os.prep_items i JOIN "
                "successbrian_os.prep_checklists c ON c.id = "
                "i.checklist_id WHERE i.due_date = %s OR "
                "c.event_id = %s", (estart.date(), eid))
            covered = cur.fetchone()[0]
            if not covered:
                flags.append((
                    "deadline-no-prep:%d" % eid,
                    "firm date '%s' lands %s with no prep "
                    "item or checklist visibly aimed at it"
                    % (title, estart.date())))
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



# Brian-instance rules live in BRIAN_INSTANCE_RULES.md beside this
# file (Wednesday sitting shape, the Wednesday roll, the 6:40
# cutoff). Planners (Altair, Meghan, weekly_planning) honor that
# file; the spans below are its code form. Brian-instance only -
# not product behavior.
# Brian's named sleep anchors (from his own record - MEMORY.md):
# he sleeps rarely and in bursts, works until ~2am (Idemia), and has three
# NAMED weekly anchors. These are protected: the gap finder never offers
# them as open time, and they outrank the generic inter-shift rule.
#   Friday 16:00-19:00 - pre-shift sleep before Fri Idemia 19:00 -> Sat 07:30
#     (Brian, 2026-10-28).
#   Sunday from 02:30, at least 4 hours - off the Idemia shift; deep weekly
#     processes run in this window, results delivered when he is awake
#     (Brian, 2026-11-28).
#   Wednesday 14:00-17:00 - rest before the Wed Idemia 17:30 shift, on a
#     Wednesday he is off Crew 2 (Brian, 2026-12-05: "if I'm off from
#     Crew 2 on a Weds, but have the 5:30pm Idemia shift, I should rest
#     1400 to 1700 that day"). The Wednesday sitting ends by 14:00 -
#     nothing scheduled runs into this span.
from zoneinfo import ZoneInfo
TZ = ZoneInfo("America/Chicago")
SLEEP_ANCHORS = [(4, "16:00", "19:00"), (6, "02:30", "06:30"), (2, "14:00", "17:00")]  # weekday Mon=0


def _sleep_spans(day0, days, shifts=()):
    """Concrete (start, end) sleep-anchor spans across the window.

    The anchors hang off the SHIFTS they serve, not the weekday alone
    (Brian, 2026-12-04: days off and holidays shift sleep and work times
    around). Friday's block applies only when the Friday-evening shift is
    actually on the calendar; Sunday's only when an overnight shift
    actually ends early Sunday. No shift -> no anchor -> the time is his.
    """
    out = []
    d0 = day0.astimezone(TZ).date()
    local_shifts = [(a.astimezone(TZ), b.astimezone(TZ)) for a, b in shifts]
    for i in range(days + 1):
        d = d0 + dt.timedelta(days=i)
        for wd, t0, t1 in SLEEP_ANCHORS:
            if d.weekday() != wd:
                continue
            if wd == 4:  # Friday block serves the Friday-evening shift
                served = any(a.date() == d and 17 <= a.hour <= 21
                             for a, b in local_shifts)
            elif wd == 2:  # Wednesday rest serves the Wed 17:30 Idemia
                # shift, and only on a Wednesday Brian is off Crew 2 -
                # no daytime shift that day (Brian, 2026-12-05)
                served = any(a.date() == d and 17 <= a.hour <= 21
                             for a, b in local_shifts) and not any(
                                 a.date() == d and a.hour < 17
                                 for a, b in local_shifts)
            elif wd == 6:  # Sunday block serves the overnight shift's end
                served = any(b.date() == d and b.hour <= 5
                             for a, b in local_shifts)
            else:
                served = True
            if not served:
                continue
            h0, m0 = (int(x) for x in t0.split(":"))
            h1, m1 = (int(x) for x in t1.split(":"))
            a = dt.datetime.combine(d, dt.time(h0, m0), tzinfo=TZ)
            b = dt.datetime.combine(d, dt.time(h1, m1), tzinfo=TZ)
            out.append((a, b))
    return out


def _transition_spans(day0, days, shifts=()):
    """The 6:40 cutoff spans (Brian, 2026-12-05): on a Saturday
    morning shaped by the Friday-evening Idemia shift, 06:40-07:00 is
    his transition - Idemia laptop off the desk, Crew 2 laptop on, a
    quick breakfast before the 07:00 Crew 2 start. The span is
    protected: the gap finder never offers it as open time, and work
    planned for that Saturday morning carries a 06:40 effective
    deadline. Two triggers create the shape (Brian, 2026-12-05: a
    Saturday Crew 2 shift creates it also): a Friday-evening shift
    (17:00-21:00 start) the night before, OR a shift starting at
    07:00 that Saturday (the Crew 2 signature). Like the sleep
    anchors, the span hangs off the shifts it serves: neither trigger
    on the calendar -> no transition span.
    At 07:00 the ecosystem records what was completed by 06:40 and
    plans forward from the new assets (BRIAN_INSTANCE_RULES.md).
    """
    out = []
    d0 = day0.astimezone(TZ).date()
    local_shifts = [(a.astimezone(TZ), b.astimezone(TZ)) for a, b in shifts]
    for i in range(days + 1):
        d = d0 + dt.timedelta(days=i)
        if d.weekday() != 5:  # Saturday
            continue
        fri = d - dt.timedelta(days=1)
        served = any(a.date() == fri and 17 <= a.hour <= 21
                     for a, b in local_shifts)
        served = served or any(a.date() == d and a.hour == 7
                                for a, b in local_shifts)
        if not served:
            continue
        a = dt.datetime.combine(d, dt.time(6, 40), tzinfo=TZ)
        b = dt.datetime.combine(d, dt.time(7, 0), tzinfo=TZ)
        out.append((a, b))
    return out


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
    busy.extend(_sleep_spans(start, days, shifts))
    busy.extend(_transition_spans(start, days, shifts))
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
    moves, blocked = propagate(chain, 1, 10)
    check(moves == {1: 10, 2: 10, 3: 10, 4: 10} and not blocked,
          "a slide propagates down the whole chain")
    check(propagate(chain, 3, 5) == ({3: 5, 4: 5}, []),
          "a mid-chain slide moves only what hangs off it")
    moves, blocked = propagate(chain, 1, 10, firm={3})
    check(moves == {1: 10, 2: 10} and blocked == [3],
          "a slide stops at a firm date and reports the "
          "collision instead of moving it")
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
    fs = dt.date(2027, 1, 22)
    healthy = assess_pileup(
        fs, dt.date(2026, 12, 20),
        [dt.date(2026, 12, 25), dt.date(2027, 1, 12),
         dt.date(2027, 1, 18), dt.date(2027, 1, 20)], [], [])
    check(healthy == [],
          "a prep plan unfolding on schedule warns about "
          "nothing")
    slipped = assess_pileup(
        fs, dt.date(2026, 12, 20),
        [dt.date(2026, 12, 15), dt.date(2027, 1, 20)], [], [])
    check(any("past due" in w for w in slipped),
          "past-due planned items in front of a firm date "
          "warn")
    converged = assess_pileup(
        fs, dt.date(2026, 12, 20),
        [dt.date(2027, 1, 20), dt.date(2027, 1, 21)],
        [dt.date(2027, 1, 19)], [dt.date(2027, 1, 21)])
    check(any("final week" in w for w in converged),
          "must-finish items from several sources in the "
          "final week warn")
    buffered = assess_pileup(
        fs, dt.date(2026, 12, 20), [], [dt.date(2027, 1, 21)],
        [])
    check(any("buffer is gone" in w for w in buffered),
          "a predecessor finishing 1 day before a firm date "
          "warns")
    d0 = dt.datetime(2026, 12, 9, 7, 0,
                     tzinfo=dt.timezone.utc)
    evs = [
        (1, "Crew 2 (Wednesday)", d0,
         d0 + dt.timedelta(hours=8), "shift", False, False),
        (2, "VA Appointment", d0 + dt.timedelta(hours=2),
         d0 + dt.timedelta(hours=3), "appointment", False,
         True),
        (3, "Some Convention — Day 1",
         d0 + dt.timedelta(days=2), d0 + dt.timedelta(days=4),
         "personal", False, False),
        (4, "Some Convention — autographs",
         d0 + dt.timedelta(days=2, hours=3),
         d0 + dt.timedelta(days=2, hours=4), "personal", False,
         False),
        (5, "Trip — travel day: out", d0 + dt.timedelta(days=9),
         d0 + dt.timedelta(days=9, hours=2), "personal", False,
         False),
        (6, "Christmas", d0, d0 + dt.timedelta(hours=24),
         "holiday", True, False),
        (7, "Survivor S51 E12", d0 + dt.timedelta(hours=1),
         d0 + dt.timedelta(hours=2), "personal", False, False),
    ]
    confs = find_conflicts(evs)
    check(any("overlaps a work shift" in c for c in confs),
          "a timed appointment inside a shift is flagged")
    check(not any("Survivor" in c for c in confs),
          "a TV episode airing during a shift is not a "
          "conflict — it needs nothing of Brian")
    check(not any("Christmas" in c for c in confs),
          "an all-day marker never conflicts — it marks a "
          "date, it does not book hours")
    check(not any("autographs" in c for c in confs),
          "a convention and its own sub-event are one "
          "complex, not a conflict")
    check(any("orphan" in c for c in confs),
          "a travel day touching nothing is flagged as an "
          "orphan")
    fri0 = dt.datetime(2026, 12, 4, 0, 0, tzinfo=TZ)  # a Friday
    fri_shift = [(dt.datetime(2026, 12, 4, 19, 0, tzinfo=TZ),
                  dt.datetime(2026, 12, 5, 7, 30, tzinfo=TZ))]
    tspans = _transition_spans(fri0, 2, fri_shift)
    check(len(tspans) == 1 and tspans[0][0].hour == 6
          and tspans[0][0].minute == 40 and tspans[0][1].hour == 7,
          "the 6:40 transition span appears after a Friday-evening shift")
    check(_transition_spans(fri0, 2, ()) == [],
          "no Friday-evening shift -> no transition span")
    crew2_sat = [(dt.datetime(2026, 12, 5, 7, 0, tzinfo=TZ),
                  dt.datetime(2026, 12, 5, 15, 30, tzinfo=TZ))]
    check(len(_transition_spans(fri0, 2, crew2_sat)) == 1,
          "a Saturday Crew 2 shift creates the 6:40 shape on its own")
    check(len(_transition_spans(fri0, 2, fri_shift + crew2_sat)) == 1,
          "both triggers together still make one transition span")
    wed0 = dt.datetime(2026, 12, 2, 0, 0, tzinfo=TZ)  # a Wednesday
    wed_idemia = [(dt.datetime(2026, 12, 2, 17, 30, tzinfo=TZ),
                   dt.datetime(2026, 12, 3, 2, 0, tzinfo=TZ))]
    wspans = _sleep_spans(wed0, 1, wed_idemia)
    check(len(wspans) == 1 and wspans[0][0].hour == 14
          and wspans[0][1].hour == 17,
          "Wednesday rest 14:00-17:00 appears when off Crew 2 with "
          "the 17:30 Idemia shift")
    wed_both = wed_idemia + [(dt.datetime(2026, 12, 2, 7, 0, tzinfo=TZ),
                              dt.datetime(2026, 12, 2, 15, 30, tzinfo=TZ))]
    check(_sleep_spans(wed0, 1, wed_both) == [],
          "a Wednesday daytime shift cancels the Wednesday rest anchor")
    check(_sleep_spans(wed0, 1, ()) == [],
          "no Wednesday Idemia shift -> no Wednesday rest anchor")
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
                     dry_run="--dry-run" in argv,
                     force="--force" in argv)
        for mid, title, old, new in done:
            print("%s #%s '%s': %s -> %s"
                  % ("WOULD SLIDE" if "--dry-run" in argv
                     else "SLID", mid, title,
                     old.date(), new.date()))
        return 0
    if len(argv) > 2 and argv[1] in ("firm", "unfirm"):
        reason = None
        if "--reason" in argv:
            reason = argv[argv.index("--reason") + 1]
        with conn.cursor() as cur:
            if argv[1] == "firm":
                cur.execute(
                    "UPDATE life_calendar.events SET is_firm "
                    "= true, firm_reason = %s WHERE id = %s",
                    (reason, int(argv[2])))
            else:
                cur.execute(
                    "UPDATE life_calendar.events SET is_firm "
                    "= false, firm_reason = NULL WHERE id = %s",
                    (int(argv[2]),))
        conn.commit()
        print("event %s is now %s"
              % (argv[2], "FIRM" if argv[1] == "firm"
                 else "ordinary"))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
