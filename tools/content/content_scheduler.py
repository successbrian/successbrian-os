#!/usr/bin/env python3
"""content_scheduler.py - B56 pieces 7-9 (content-system s4 scheduling).

Spec CONTENT_SYSTEM_SPEC.md section 4: per-publication weekly slots
generalize the one legacy Medium slot, with the same refusal rules
(wrong audience refuses, filled week refuses, double-slotting refuses),
and the carry-forward law (a missed slot reschedules; it never vanishes
and is never counted as handled).

The planner consumes the s3 ranker (content_ranker.rank, DEFAULT
basis) and the publications registry (active rows with
cadence_per_week > 0 - today that is Medium 1/wk, serves
audience-sbos) and proposes slot fills for the next N ISO weeks.
Piece 8 adds the writer: article_slots is generalized to
(publication_ref, week, slot_no) by article_slots_generalize.sql,
and --apply writes a plan into it in one transaction, idempotently
(conflicts insert nothing and are named, never overwritten).
--apply is a desk action, not a cycle default: a written slot is a
schedule Brian can be held to, so cycles prove the writer with a
rolled-back probe and leave the live apply to the desk/Brian.
Piece 9 lands written slots on the one calendar: --calendar-sync
(desk action, like --apply) inserts one life_calendar todo per
planned slot (Monday 09:00 America/Chicago of the slot week),
idempotently via a marker in notes; a row Brian cancelled is never
resurrected. --calendar-check proves every planned slot has exactly
one landed row and names orphan markers. Carry-forward stays the
calendar engine's job: a missed slot row carries, never vanishes.

Honesty rules, same as the ranker:
  - eligible ideas are ranked ideas whose serves_ref matches the
    publication's serves (or ref); anything else is wrong-audience
    and refused, never substituted to fill a week
  - an idea already in article_slots, or already planned in an
    earlier week of this plan, is never planned again
  - a week already holding a legacy article_slots row counts as
    filled and is not proposed over
  - fractional cadence (e.g. 0.5/wk) is a named unknown, skipped
    loudly - v1 plans whole slots per week only
  - when eligible ideas run out, the shortfall is named per week,
    never backfilled from another audience

Usage: content_scheduler.py [--plan] [--weeks N] [--json]
       content_scheduler.py --check [--weeks N]
       content_scheduler.py --apply [--weeks N]   (desk action)
       content_scheduler.py --slots | --slots-check
       content_scheduler.py --calendar-sync   (desk action)
       content_scheduler.py --calendar-check
       content_scheduler.py --selftest
"""
import json
import re
import subprocess
import sys
from datetime import date, timedelta

import content_ranker

DB = ["psql", "-d", "ecosystem_central", "-At"]


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch_publications():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'ref', ref, 'platform', platform, 'serves', coalesce(serves,''), "
        "'cadence_per_week', cadence_per_week::float) order by ref), '[]') "
        "from campaignsdesk.publications "
        "where status='active' and cadence_per_week > 0")
    return json.loads(rows[0]) if rows else []


def fetch_slots():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'week', week, 'idea_id', idea_id, "
        "'publication_ref', publication_ref, 'slot_no', slot_no, "
        "'status', status)), '[]') "
        "from campaignsdesk.article_slots")
    return json.loads(rows[0]) if rows else []


def week_label(d):
    iso = d.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def next_monday(today=None):
    today = today or date.today()
    return today + timedelta(days=(7 - today.weekday()) % 7 or 7)


def plan_from(publications, ranked, slots, start, weeks=4):
    """Pure planner: proposals + named shortfalls/refusals, no I/O."""
    slotted_ids = {s["idea_id"] for s in slots
                   if s.get("status", "planned") != "cancelled"}
    # filled = per (publication, week) count of live slots; a slot
    # with no publication_ref is a legacy row and fills every
    # publication's week (pre-generalization shape, defensive).
    filled = {}
    for s in slots:
        if s.get("status", "planned") == "cancelled":
            continue
        key = (s.get("publication_ref"), s["week"])
        filled[key] = filled.get(key, 0) + 1
    planned_ids = set()
    proposals, shortfalls, notes = [], [], []
    for pub in publications:
        cadence = float(pub["cadence_per_week"])
        if cadence != int(cadence) or cadence < 1:
            notes.append(
                f"{pub['ref']}: cadence {cadence}/wk is not a whole "
                "number of weekly slots - named unknown, skipped in v1")
            continue
        capacity = int(cadence)
        audience = {pub.get("serves", ""), pub["ref"]} - {""}
        eligible = [r for r in ranked
                    if r["serves_ref"].strip() in audience
                    and r["id"] not in slotted_ids]
        cursor = 0
        for w in range(weeks):
            label = week_label(start + timedelta(weeks=w))
            already = (filled.get((pub["ref"], label), 0)
                       + filled.get((None, label), 0))
            if already >= capacity:
                notes.append(
                    f"{pub['ref']} {label}: article_slots already "
                    f"fills this week ({already}/{capacity}) - "
                    "refused, not proposed over")
                continue
            picks = []
            while len(picks) < capacity - already and cursor < len(eligible):
                cand = eligible[cursor]
                cursor += 1
                if cand["id"] in planned_ids:
                    continue  # double-slotting refused
                planned_ids.add(cand["id"])
                picks.append({"idea_id": cand["id"],
                              "score": cand["score"],
                              "topic": cand["topic"]})
            for p in picks:
                proposals.append({"publication_ref": pub["ref"],
                                  "week": label, **p})
            if len(picks) + already < capacity:
                shortfalls.append({
                    "publication_ref": pub["ref"], "week": label,
                    "needed": capacity, "proposed": len(picks) + already,
                    "reason": "eligible ranked ideas exhausted for "
                              f"audience {sorted(audience)}; wrong-"
                              "audience ideas are refused, not substituted"})
    return {"start_week": week_label(start), "weeks": weeks,
            "publications": [p["ref"] for p in publications],
            "proposals": proposals, "shortfalls": shortfalls,
            "notes": notes,
            "carry_forward": "a missed slot reschedules; it never "
                             "vanishes and is never counted as handled",
            "writes": "none unless --apply/--calendar-sync "
                      "(desk actions)"}


def live_plan(weeks=4):
    ranked = content_ranker.rank()["ranked"]
    return plan_from(fetch_publications(), ranked, fetch_slots(),
                     next_monday(), weeks=weeks)


def check_plan(plan):
    ids = [p["idea_id"] for p in plan["proposals"]]
    assert len(ids) == len(set(ids)), "double-slotted idea in plan"
    per_week = {}
    for p in plan["proposals"]:
        key = (p["publication_ref"], p["week"])
        per_week[key] = per_week.get(key, 0) + 1
    return per_week


REF_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
WEEK_RE = re.compile(r"^\d{4}-W\d{2}$")


def apply_sql(proposals, existing=()):
    """Pure: one idempotent insert statement for a plan's proposals.

    slot_no continues past existing live slots in the same
    (publication, week). ON CONFLICT DO NOTHING covers both the
    slot PK and unique(idea_id): a conflict inserts nothing and is
    named by the read-back, never overwritten."""
    taken = {}
    for s in existing:
        if s.get("status", "planned") == "cancelled":
            continue
        key = (s.get("publication_ref"), s["week"])
        taken[key] = max(taken.get(key, 0), int(s.get("slot_no", 1)))
    values = []
    for prop in proposals:
        ref, week = prop["publication_ref"], prop["week"]
        if not REF_RE.match(ref) or not WEEK_RE.match(week):
            raise ValueError(f"unsafe slot key {ref!r} {week!r}")
        key = (ref, week)
        taken[key] = taken.get(key, 0) + 1
        values.append(
            f"('{ref}', '{week}', {taken[key]}, "
            f"{int(prop['idea_id'])}, 'planned', "
            f"'content_scheduler', {float(prop['score']):.2f})")
    if not values:
        return None
    return ("insert into campaignsdesk.article_slots "
            "(publication_ref, week, slot_no, idea_id, status, "
            "source, planned_score) values " + ", ".join(values) +
            " on conflict do nothing "
            "returning publication_ref, week, slot_no, idea_id")


def apply_plan(plan):
    """Write proposals in one transaction; read back every proposal
    and name any that a conflict refused. Returns (inserted, refused)."""
    sql = apply_sql(plan["proposals"], fetch_slots())
    if sql is None:
        return [], []
    inserted = run(sql)
    slots = {(s["publication_ref"], s["week"], s["idea_id"])
             for s in fetch_slots()}
    refused = [p for p in plan["proposals"]
               if (p["publication_ref"], p["week"], p["idea_id"])
               not in slots]
    return inserted, refused


def slots_check():
    slots = fetch_slots()
    pubs = {p["ref"]: p for p in fetch_publications()}
    problems = []
    per_week = {}
    for s in slots:
        if s.get("status", "planned") == "cancelled":
            continue
        if not WEEK_RE.match(s["week"]):
            problems.append(f"bad week {s['week']!r}")
        key = (s["publication_ref"], s["week"])
        per_week[key] = per_week.get(key, 0) + 1
    for (ref, week), n in sorted(per_week.items()):
        pub = pubs.get(ref)
        if pub is None:
            problems.append(
                f"{ref} {week}: {n} slot(s) but no active cadenced "
                "publication - named, not hidden")
        elif n > int(float(pub["cadence_per_week"])):
            problems.append(
                f"{ref} {week}: {n} slots over cadence "
                f"{pub['cadence_per_week']}/wk")
    return slots, problems


def week_monday(label):
    """ISO week label 'YYYY-Www' -> that week's Monday (date)."""
    if not WEEK_RE.match(label):
        raise ValueError(f"bad week {label!r}")
    return date.fromisocalendar(int(label[:4]), int(label[6:]), 1)


def slot_marker(slot):
    return (f"content-slot:{slot['publication_ref']}:{slot['week']}:"
            f"{int(slot['slot_no'])}:idea:{int(slot['idea_id'])}")


def calendar_row(slot):
    """Pure: the life_calendar row a planned slot lands as."""
    topic = (slot.get("topic") or "").strip()[:110]
    title = (f"Content slot {slot['publication_ref']} {slot['week']} "
             f"#{int(slot['slot_no'])}: idea {int(slot['idea_id'])}"
             + (f" - {topic}" if topic else ""))
    return {"marker": slot_marker(slot), "title": title,
            "event_date": f"{week_monday(slot['week']).isoformat()} "
                          "09:00 America/Chicago"}


def _esc(text):
    return text.replace("'", "''")


def calendar_sync_sql(slots):
    """Pure: idempotent inserts, one per planned slot. A marker in
    notes is the identity: re-running inserts nothing, and a row
    Brian cancelled still carries the marker, so it is never
    resurrected. Cancelled slots land nothing."""
    stmts = []
    for slot in slots:
        if slot.get("status", "planned") == "cancelled":
            continue
        if not REF_RE.match(slot["publication_ref"]):
            raise ValueError(f"unsafe ref {slot['publication_ref']!r}")
        row = calendar_row(slot)
        stmts.append(
            "insert into successbrian_os.life_calendar "
            "(title, event_date, event_type, status, notes, "
            "is_hard_date) select "
            f"'{_esc(row['title'])}', "
            f"'{row['event_date']}'::timestamptz, 'todo', "
            f"'scheduled', '{row['marker']} "
            "(content_scheduler --calendar-sync; carry-forward "
            "applies)', false where not exists (select 1 from "
            "successbrian_os.life_calendar where notes like "
            f"'{row['marker']} %') returning id, title")
    return stmts


def fetch_slots_with_topics():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'week', s.week, 'idea_id', s.idea_id, "
        "'publication_ref', s.publication_ref, "
        "'slot_no', s.slot_no, 'status', s.status, "
        "'topic', coalesce(i.raw_idea,'')) "
        "order by s.week, s.publication_ref, s.slot_no), '[]') "
        "from campaignsdesk.article_slots s "
        "left join campaignsdesk.article_ideas i on i.id = s.idea_id")
    return json.loads(rows[0]) if rows else []


def fetch_calendar_markers():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'id', id, 'status', status, "
        "'marker', split_part(notes, ' ', 1))), '[]') "
        "from successbrian_os.life_calendar "
        "where notes like 'content-slot:%'")
    return json.loads(rows[0]) if rows else []


def calendar_check():
    slots = [s for s in fetch_slots_with_topics()
             if s.get("status", "planned") != "cancelled"]
    landed = fetch_calendar_markers()
    problems = []
    by_marker = {}
    for row in landed:
        by_marker.setdefault(row["marker"], []).append(row)
    wanted = {slot_marker(s) for s in slots}
    for marker in sorted(wanted):
        n = len(by_marker.get(marker, []))
        if n == 0:
            problems.append(f"{marker}: planned slot not on calendar")
        elif n > 1:
            problems.append(f"{marker}: {n} calendar rows, want 1")
    for marker in sorted(set(by_marker) - wanted):
        problems.append(
            f"{marker}: calendar row with no live planned slot "
            "(orphan - named, not deleted)")
    return slots, landed, problems


def calendar_sync():
    slots = fetch_slots_with_topics()
    inserted = []
    for stmt in calendar_sync_sql(slots):
        inserted.extend(run(stmt))
    return slots, inserted


def selftest():
    pubs = [{"ref": "medium", "platform": "medium",
             "serves": "audience-sbos", "cadence_per_week": 1},
            {"ref": "half", "platform": "x", "serves": "audience-x",
             "cadence_per_week": 0.5}]
    ranked = [
        {"id": 1, "score": 50, "serves_ref": "audience-sbos", "topic": "a"},
        {"id": 2, "score": 49, "serves_ref": "tv-blog", "topic": "wrong"},
        {"id": 3, "score": 48, "serves_ref": "audience-sbos", "topic": "c"},
        {"id": 4, "score": 47, "serves_ref": "audience-sbos", "topic": "d"},
    ]
    start = date(2026, 12, 14)  # a Monday
    # id 3 already slotted in the first planned week: week refused,
    # id 3 never re-planned, wrong-audience id 2 never substituted
    plan = plan_from(pubs, ranked,
                     [{"week": week_label(start), "idea_id": 3}],
                     start, weeks=3)
    ids = [p["idea_id"] for p in plan["proposals"]]
    assert ids == [1, 4], ids
    assert plan["shortfalls"] == [], plan["shortfalls"]
    assert any("already fills" in n for n in plan["notes"])
    assert any("not a whole" in n for n in plan["notes"])
    # exhaustion names a shortfall instead of backfilling
    plan2 = plan_from(pubs[:1], ranked, [], start, weeks=5)
    assert [p["idea_id"] for p in plan2["proposals"]] == [1, 3, 4]
    assert len(plan2["shortfalls"]) == 2
    check_plan(plan)
    check_plan(plan2)
    # writer probe: insert + double-slot refusal inside a transaction
    # that rolls back - zero residue, live slots untouched
    probe = [{"publication_ref": "medium", "week": "2099-W01",
              "idea_id": -213801, "score": 1.0},
             {"publication_ref": "medium", "week": "2099-W02",
              "idea_id": -213801, "score": 1.0}]
    out = subprocess.run(
        DB + ["-v", "ON_ERROR_STOP=1"], capture_output=True, text=True,
        input="begin;\n" + apply_sql(probe) + ";\nrollback;\n")
    assert out.returncode == 0, out.stderr
    landed = [l for l in out.stdout.splitlines() if "2099" in l]
    assert len(landed) == 1 and "2099-W01" in landed[0], landed
    residue = run("select count(*) from campaignsdesk.article_slots "
                  "where idea_id = -213801")
    assert residue == ["0"], residue
    slots, problems = slots_check()
    assert problems == [], problems
    # calendar landing probe: sync SQL lands one row, re-run lands
    # nothing, a cancelled slot lands nothing - all rolled back
    assert week_monday("2026-W51") == date(2026, 12, 14)
    probe_slot = {"publication_ref": "medium", "week": "2099-W01",
                  "slot_no": 1, "idea_id": -213901,
                  "status": "planned", "topic": "probe 'quoted' topic"}
    stmts = calendar_sync_sql([probe_slot,
                               {**probe_slot, "slot_no": 2,
                                "status": "cancelled"}])
    assert len(stmts) == 1, stmts
    out = subprocess.run(
        DB + ["-v", "ON_ERROR_STOP=1"], capture_output=True, text=True,
        input="begin;\n" + stmts[0] + ";\n" + stmts[0] +
              ";\nrollback;\n")
    assert out.returncode == 0, out.stderr
    landed = [l for l in out.stdout.splitlines()
              if "Content slot medium 2099-W01" in l]
    assert len(landed) == 1, landed
    residue = run("select count(*) from successbrian_os.life_calendar "
                  "where notes like 'content-slot:medium:2099-W01%'")
    assert residue == ["0"], residue
    _cslots, _clanded, cproblems = calendar_check()
    assert cproblems == [], cproblems
    # live shape: cadenced publications exist and plan is consistent
    live = live_plan(weeks=4)
    check_plan(live)
    assert live["publications"], "no active cadenced publications"
    print(f"CONTENT_SCHEDULER_OK selftest=1 live_publications="
          f"{','.join(live['publications'])} "
          f"live_proposals={len(live['proposals'])} "
          f"live_shortfalls={len(live['shortfalls'])} "
          f"slots={len(slots)} apply_probe=1 calendar_probe=1 "
          f"calendar_landed={len(_clanded)}")
    return 0


def main(argv):
    weeks = 4
    if "--weeks" in argv:
        weeks = int(argv[argv.index("--weeks") + 1])
    if "--selftest" in argv:
        return selftest()
    if "--slots" in argv or "--slots-check" in argv:
        slots, problems = slots_check()
        for s in sorted(slots, key=lambda s: (s["week"],
                                              s["publication_ref"],
                                              s["slot_no"])):
            print(f"  {s['week']} {s['publication_ref']} "
                  f"#{s['slot_no']} idea {s['idea_id']} {s['status']}")
        for prob in problems:
            print(f"  PROBLEM {prob}")
        if problems:
            return 1
        print(f"CONTENT_SLOTS_OK slots={len(slots)} problems=0")
        return 0
    if "--calendar-check" in argv:
        cslots, landed, problems = calendar_check()
        for prob in problems:
            print(f"  PROBLEM {prob}")
        if problems:
            return 1
        print(f"CONTENT_CALENDAR_OK slots={len(cslots)} "
              f"landed={len(landed)} problems=0")
        return 0
    if "--calendar-sync" in argv:
        cslots, inserted = calendar_sync()
        for row in inserted:
            print(f"  landed {row}")
        _s, _l, problems = calendar_check()
        for prob in problems:
            print(f"  PROBLEM {prob}")
        print(f"CONTENT_CALENDAR_SYNCED inserted={len(inserted)} "
              f"slots={len(cslots)} problems={len(problems)}")
        return 1 if problems else 0
    if "--apply" in argv:
        plan = live_plan(weeks=weeks)
        check_plan(plan)
        inserted, refused = apply_plan(plan)
        for row in inserted:
            print(f"  slotted {row}")
        for p in refused:
            print(f"  REFUSED (conflict, not overwritten) "
                  f"{p['week']} {p['publication_ref']} idea {p['idea_id']}")
        print(f"CONTENT_SLOTS_APPLIED inserted={len(inserted)} "
              f"refused={len(refused)} shortfall={len(plan['shortfalls'])}")
        return 1 if refused else 0
    plan = live_plan(weeks=weeks)
    if "--check" in argv:
        check_plan(plan)
        print(f"CONTENT_SCHEDULER_OK plan={len(plan['proposals'])} "
              f"shortfall={len(plan['shortfalls'])} "
              f"start={plan['start_week']} weeks={weeks}")
        return 0
    if "--json" in argv:
        print(json.dumps(plan, indent=1))
        return 0
    print(f"slot-fill plan from {plan['start_week']} ({weeks} weeks, "
          f"publications: {', '.join(plan['publications']) or 'none'})")
    for p in plan["proposals"]:
        print(f"  {p['week']} {p['publication_ref']} "
              f"idea {p['idea_id']} score {p['score']}: {p['topic']}")
    for s in plan["shortfalls"]:
        print(f"  SHORTFALL {s['week']} {s['publication_ref']}: "
              f"{s['proposed']}/{s['needed']} - {s['reason']}")
    for n in plan["notes"]:
        print(f"  NOTE {n}")
    print(f"  carry-forward: {plan['carry_forward']}")
    print(f"  writes: {plan['writes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
