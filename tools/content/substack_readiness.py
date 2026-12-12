#!/usr/bin/env python3
"""substack_readiness.py - B56 piece 11 (content-system s5 part 1).

Spec CONTENT_SYSTEM_SPEC.md section 4 + R4: Substack cadence is
1 long-form post/week, and s5 sets it in the publications registry
(it was NULL live, verified 2026-12-11 cycle 2142). Posting stays
draft-prep + assisted in Brian's editor session; no cookie tooling,
ever; this tool never publishes and never sends email (Brian's
2026-12-11 default: post, no email, unless he says send).

This piece:
  - --apply-cadence: idempotently set cadence_per_week=1 on the
    active substack registry row; refuses if the row is missing or
    not active; read-back verified. Reversible (one column).
  - --report / --json: readiness picture from live tables -
    registry row, substack renditions by format/state, article
    slots for substack, subscription_registry rows for the
    substack surface, reach_daily_activity substack rows.
  - --check: fails only on machinery state this piece owns
    (registry row missing/inactive, cadence not 1, url missing).
    Known gaps (0 subscription rows, no reach rows, no notes
    renditions, no slots yet) are NAMED in the report, never
    counted as ready and never fail the machinery check - they
    are desk/Brian actions (first import, first slot apply,
    Notes cadence), same honesty family as content_analytics.
  - --selftest: pure summarize() fixtures.

Usage: substack_readiness.py [--report] [--json]
       substack_readiness.py --apply-cadence
       substack_readiness.py --check
       substack_readiness.py --selftest
"""
import json
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At"]
TARGET_CADENCE = 1


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    pub = run(
        "select coalesce(json_agg(json_build_object("
        "'ref', ref, 'url', url, 'status', status, "
        "'cadence_per_week', cadence_per_week)), '[]') "
        "from campaignsdesk.publications where ref='substack'")
    rend = run(
        "select coalesce(json_agg(json_build_object("
        "'format', format, 'state', state, 'n', n)), '[]') "
        "from (select r.format, r.state, count(*) n "
        "from campaignsdesk.renditions r "
        "join campaignsdesk.publications p on p.id=r.publication_id "
        "where p.ref='substack' group by r.format, r.state) x")
    slots = run(
        "select json_build_object('slots', count(*), "
        "'planned', count(*) filter (where status='planned')) "
        "from campaignsdesk.article_slots "
        "where publication_ref='substack'")
    subs = run(
        "select json_build_object('rows', count(*), 'subscribed', "
        "count(*) filter (where status='subscribed')) "
        "from successbrian_os.subscription_registry "
        "where surface='substack'")
    reach = run(
        "select json_build_object('rows', count(*), "
        "'latest', max(day_date)) "
        "from successbrian_os.reach_daily_activity "
        "where platform='substack'")
    return {
        "publication": (json.loads(pub[0])[0]
                        if pub and json.loads(pub[0]) else None),
        "renditions": json.loads(rend[0]) if rend else [],
        "slots": json.loads(slots[0]) if slots else {},
        "subscriptions": json.loads(subs[0]) if subs else {},
        "reach": json.loads(reach[0]) if reach else {},
    }


def summarize(data):
    """Pure summary: machinery verdict + named gaps, no I/O."""
    pub = data.get("publication")
    gaps = []
    machinery_ok = True
    if pub is None:
        machinery_ok = False
        gaps.append("registry row ref='substack' missing")
    else:
        if pub.get("status") != "active":
            machinery_ok = False
            gaps.append(f"registry status is {pub.get('status')!r}, "
                        f"not 'active'")
        if pub.get("cadence_per_week") != TARGET_CADENCE:
            machinery_ok = False
            gaps.append(f"cadence_per_week is "
                        f"{pub.get('cadence_per_week')!r}, "
                        f"spec s5 target is {TARGET_CADENCE}")
        if not pub.get("url"):
            machinery_ok = False
            gaps.append("registry url missing")

    rend = data.get("renditions", [])
    rend_total = sum(r["n"] for r in rend)
    notes = sum(r["n"] for r in rend if r["format"] == "note")
    if notes == 0:
        gaps.append("no Notes renditions (R4 wants 3-5 Notes/week "
                    "as their own rendition type; none exist yet)")
    slots = data.get("slots", {})
    if not slots.get("slots"):
        gaps.append("no article_slots for substack yet (first live "
                    "slot apply is a desk/Brian scheduling action)")
    subs = data.get("subscriptions", {})
    if not subs.get("rows"):
        gaps.append("subscription_registry has 0 substack rows "
                    "(first real import not done; list size is "
                    "unmeasured, not zero subscribers)")
    reach = data.get("reach", {})
    if not reach.get("rows"):
        gaps.append("reach_daily_activity has no substack rows "
                    "(spec s6 platform row absent)")

    return {
        "machinery_ok": machinery_ok,
        "cadence_per_week": pub.get("cadence_per_week") if pub else None,
        "renditions_total": rend_total,
        "notes_renditions": notes,
        "slots": slots.get("slots", 0),
        "subscription_rows": subs.get("rows", 0),
        "reach_rows": reach.get("rows", 0),
        "gaps": gaps,
    }


def apply_cadence():
    rows = run(
        "update campaignsdesk.publications "
        f"set cadence_per_week={TARGET_CADENCE} "
        "where ref='substack' and status='active' "
        f"and cadence_per_week is distinct from {TARGET_CADENCE} "
        "returning ref")
    data = fetch()
    s = summarize(data)
    if not s["machinery_ok"]:
        print("SUBSTACK_CADENCE_FAIL " + "; ".join(s["gaps"]))
        return 1
    updated = sum(1 for r in rows if r == "substack")
    print(f"SUBSTACK_CADENCE_OK updated={updated} "
          f"cadence_per_week={s['cadence_per_week']} "
          f"(idempotent; 0 = already set)")
    return 0


def report(data, s):
    pub = data.get("publication") or {}
    lines = [
        f"SUBSTACK_READINESS ref=substack status={pub.get('status')} "
        f"url={pub.get('url')} "
        f"cadence_per_week={s['cadence_per_week']}",
        f"renditions total={s['renditions_total']} "
        f"notes={s['notes_renditions']} slots={s['slots']} "
        f"subscription_rows={s['subscription_rows']} "
        f"reach_rows={s['reach_rows']}",
        "posting_level=draft-prep+assisted (Brian editor session; "
        "no cookie tooling; post-no-email default)",
    ]
    lines += [f"GAP {g}" for g in s["gaps"]]
    return lines


def selftest():
    ready = {
        "publication": {"ref": "substack", "status": "active",
                        "url": "https://example.invalid",
                        "cadence_per_week": 1},
        "renditions": [{"format": "article", "state": "idea", "n": 3},
                       {"format": "note", "state": "drafted", "n": 4}],
        "slots": {"slots": 2, "planned": 2},
        "subscriptions": {"rows": 10, "subscribed": 9},
        "reach": {"rows": 5, "latest": "2026-12-11"},
    }
    s = summarize(ready)
    assert s["machinery_ok"] and s["gaps"] == [], s

    unset = json.loads(json.dumps(ready))
    unset["publication"]["cadence_per_week"] = None
    unset["renditions"] = [{"format": "article", "state": "idea", "n": 3}]
    unset["slots"] = {"slots": 0, "planned": 0}
    unset["subscriptions"] = {"rows": 0, "subscribed": 0}
    unset["reach"] = {"rows": 0, "latest": None}
    s = summarize(unset)
    assert not s["machinery_ok"], s
    assert len(s["gaps"]) == 5, s["gaps"]

    missing = dict(ready, publication=None)
    s = summarize(missing)
    assert not s["machinery_ok"], s
    print("SELFTEST OK substack_readiness fixtures=3")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--apply-cadence" in argv:
        return apply_cadence()
    data = fetch()
    s = summarize(data)
    if "--json" in argv:
        print(json.dumps({"data": data, "summary": s}, indent=1,
                         default=str))
        return 0
    for line in report(data, s):
        print(line)
    if "--check" in argv:
        if s["machinery_ok"]:
            print("SUBSTACK_READINESS_OK")
            return 0
        print("SUBSTACK_READINESS_FAIL")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
