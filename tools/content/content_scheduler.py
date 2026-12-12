#!/usr/bin/env python3
"""content_scheduler.py - B56 piece 7 (content-system s4 scheduling, v1 plan).

Spec CONTENT_SYSTEM_SPEC.md section 4: per-publication weekly slots
generalize the one legacy Medium slot, with the same refusal rules
(wrong audience refuses, filled week refuses, double-slotting refuses),
and the carry-forward law (a missed slot reschedules; it never vanishes
and is never counted as handled).

v1 is a READ-ONLY planner. It consumes the s3 ranker
(content_ranker.rank, DEFAULT basis) and the publications registry
(active rows with cadence_per_week > 0 - today that is Medium 1/wk,
serves audience-sbos) and proposes slot fills for the next N ISO
weeks. It writes NOTHING: article_slots still has the legacy
(week, idea_id) shape with no publication_ref, so actually slotting -
and landing slots on the one calendar through Atlas - is the next
piece, not assumed here. A plan is a proposal for the desk, never a
schedule Brian is held to.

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
       content_scheduler.py --selftest
"""
import json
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
        "'week', week, 'idea_id', idea_id)), '[]') "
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
    slotted_ids = {s["idea_id"] for s in slots}
    filled_weeks = {s["week"] for s in slots}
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
            if label in filled_weeks:
                notes.append(
                    f"{pub['ref']} {label}: legacy article_slots row "
                    "already fills this week - refused, not proposed over")
                continue
            picks = []
            while len(picks) < capacity and cursor < len(eligible):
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
            if len(picks) < capacity:
                shortfalls.append({
                    "publication_ref": pub["ref"], "week": label,
                    "needed": capacity, "proposed": len(picks),
                    "reason": "eligible ranked ideas exhausted for "
                              f"audience {sorted(audience)}; wrong-"
                              "audience ideas are refused, not substituted"})
    return {"start_week": week_label(start), "weeks": weeks,
            "publications": [p["ref"] for p in publications],
            "proposals": proposals, "shortfalls": shortfalls,
            "notes": notes,
            "carry_forward": "a missed slot reschedules; it never "
                             "vanishes and is never counted as handled",
            "writes": "none - proposal only; slotting + calendar "
                      "landing is the next piece"}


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
    # live shape: cadenced publications exist and plan is consistent
    live = live_plan(weeks=4)
    check_plan(live)
    assert live["publications"], "no active cadenced publications"
    print(f"CONTENT_SCHEDULER_OK selftest=1 live_publications="
          f"{','.join(live['publications'])} "
          f"live_proposals={len(live['proposals'])} "
          f"live_shortfalls={len(live['shortfalls'])}")
    return 0


def main(argv):
    weeks = 4
    if "--weeks" in argv:
        weeks = int(argv[argv.index("--weeks") + 1])
    if "--selftest" in argv:
        return selftest()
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
