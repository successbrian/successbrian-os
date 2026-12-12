#!/usr/bin/env python3
"""content_system.py - B56 piece 14 (content-system s8 QA enablement).

Spec CONTENT_SYSTEM_SPEC.md section 10 registered two QA checks
disabled at staging (QA 833 content-system-cadence-current, QA 834
content-system-attribution-current) pointing at this file, to enable
at s8 when the machinery exists. It now does: article_slots
generalized + slot writer (piece 8), calendar landing (piece 9),
analytics joins (piece 10), posting paths (piece 13).

This tool is the checks' machinery. Following the B56 honesty
pattern (pieces 10-13): a check FAILS only on machinery drift it
owns; live-use gaps are NAMED in the output, never counted as
ready, and never silently passed over.

  cadence: every active publication with cadence_per_week > 0 is
    listed with its slot counts (total / current ISO week /
    overdue planned). Machinery failures: a slot whose
    publication_ref is not in the registry, a slot status outside
    the known set, a malformed week label. Gaps named: cadence
    surface with zero slots at all (first live slot apply still
    owed), cadence surface short of its weekly cadence this week,
    overdue planned slots (a slot that neither filled nor carried
    forward - the section 10 "vanished slot" shape, named per
    slot; tightening this to a hard failure is a review decision
    once live slot apply is routine).
  attribution: published renditions with/without campaign,
    content_finance rows and how many join to a rendition item.
    Machinery failures: whitespace-only campaign values (data
    hygiene drift), finance rows with no content_idea_id.
    Gaps named: published renditions missing campaign, empty
    content_finance, finance rows joining no rendition.
  selftest: pure summarize fixtures; prints CONTENT_SYSTEM_SELFTEST OK.

Usage: content_system.py selftest|cadence|attribution [--workdir DIR]
(--workdir accepted for the registered QA spec; read-only, unused.)
It never posts, publishes, sends, or writes.
"""
import json
import re
import subprocess
import sys
from datetime import date

DB = ["psql", "-d", "ecosystem_central", "-At"]
WEEK_RE = re.compile(r"^\d{4}-W\d{2}$")
SLOT_STATUSES = {"planned", "filled", "carried", "published",
                 "cancelled"}


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True,
                         text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def week_label(d):
    iso = d.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def summarize_cadence(pubs, slots, today=None):
    """pubs: [{ref,cadence_per_week}] active w/ cadence>0.
    slots: [{publication_ref,week,status}] all slots.
    registry_refs carried on pubs entries as 'registry' list on
    first element is ugly; pass all refs via pubs_all key."""
    today = today or date.today()
    cur = week_label(today)
    gaps, broken = [], []
    registry = set(pubs.get("registry", []))
    surfaces = []
    for pub in pubs["cadence"]:
        mine = [s for s in slots
                if s["publication_ref"] == pub["ref"]]
        this_week = [s for s in mine if s["week"] == cur
                     and s["status"] != "cancelled"]
        overdue = [s for s in mine if s["week"] < cur
                   and s["status"] == "planned"]
        surfaces.append({"ref": pub["ref"],
                         "cadence_per_week":
                             pub["cadence_per_week"],
                         "slots_total": len(mine),
                         "slots_this_week": len(this_week),
                         "overdue_planned": len(overdue)})
        if not mine:
            gaps.append(f"{pub['ref']}: cadence "
                        f"{pub['cadence_per_week']}/wk but zero "
                        f"slots ever (first live slot apply owed)")
        elif len(this_week) < pub["cadence_per_week"]:
            gaps.append(f"{pub['ref']}: {len(this_week)} slot(s) "
                        f"in {cur}, cadence "
                        f"{pub['cadence_per_week']}/wk")
        for s in overdue:
            gaps.append(f"{pub['ref']}: overdue planned slot "
                        f"{s['week']} neither filled nor carried")
    for s in slots:
        if registry and s["publication_ref"] not in registry:
            broken.append(f"slot ref {s['publication_ref']} not "
                          f"in publications registry")
        if s["status"] not in SLOT_STATUSES:
            broken.append(f"slot {s['publication_ref']} "
                          f"{s['week']}: unknown status "
                          f"{s['status']!r}")
        if not WEEK_RE.match(s["week"] or ""):
            broken.append(f"slot {s['publication_ref']}: "
                          f"malformed week {s['week']!r}")
    return {"week": cur, "surfaces": surfaces, "gaps": gaps,
            "broken": sorted(set(broken))}


def summarize_attribution(rend, finance):
    """rend: [{state,campaign}] published only.
    finance: [{content_idea_id, joins_rendition}] all rows."""
    gaps, broken = [], []
    missing = [r for r in rend if not (r["campaign"] or "").strip()]
    ws = [r for r in rend if r["campaign"]
          and not r["campaign"].strip()]
    if ws:
        broken.append(f"{len(ws)} published rendition(s) with "
                      f"whitespace-only campaign")
    if missing:
        gaps.append(f"{len(missing)}/{len(rend)} published "
                    f"renditions missing campaign attribution")
    if not finance:
        gaps.append("content_finance empty (0 rows; population "
                    "still owed)")
    no_idea = [f for f in finance if f["content_idea_id"] is None]
    if no_idea:
        broken.append(f"{len(no_idea)} content_finance row(s) "
                      f"with no content_idea_id")
    unjoined = [f for f in finance if not f["joins_rendition"]]
    if finance and unjoined:
        gaps.append(f"{len(unjoined)}/{len(finance)} "
                    f"content_finance rows join no rendition")
    return {"published": len(rend),
            "campaign_missing": len(missing),
            "finance_rows": len(finance),
            "finance_joined": len(finance) - len(unjoined),
            "gaps": gaps, "broken": broken}


def fetch_cadence():
    cadence = json.loads(run(
        "select coalesce(json_agg(json_build_object("
        "'ref', ref, 'cadence_per_week', cadence_per_week::float) "
        "order by ref), '[]') from campaignsdesk.publications "
        "where status='active' and cadence_per_week > 0")[0])
    registry = json.loads(run(
        "select coalesce(json_agg(ref), '[]') "
        "from campaignsdesk.publications")[0])
    slots = json.loads(run(
        "select coalesce(json_agg(json_build_object("
        "'publication_ref', publication_ref, 'week', week, "
        "'status', status)), '[]') "
        "from campaignsdesk.article_slots")[0])
    return {"cadence": cadence, "registry": registry}, slots


def fetch_attribution():
    rend = json.loads(run(
        "select coalesce(json_agg(json_build_object("
        "'state', state, 'campaign', campaign)), '[]') "
        "from campaignsdesk.renditions where state='published'")[0])
    finance = json.loads(run(
        "select coalesce(json_agg(json_build_object("
        "'content_idea_id', f.content_idea_id, "
        "'joins_rendition', exists (select 1 "
        "from campaignsdesk.renditions r "
        "where r.item_id = f.content_idea_id))), '[]') "
        "from public.content_finance f")[0])
    return rend, finance


def selftest():
    pubs = {"cadence": [{"ref": "substack",
                         "cadence_per_week": 1.0},
                        {"ref": "medium",
                         "cadence_per_week": 1.0}],
            "registry": ["substack", "medium"]}
    cur = week_label(date(2026, 12, 11))
    slots = [{"publication_ref": "substack", "week": cur,
              "status": "planned"},
             {"publication_ref": "substack", "week": "2026-W49",
              "status": "planned"}]
    r = summarize_cadence(pubs, slots, today=date(2026, 12, 11))
    assert r["broken"] == [], r
    assert any("medium: cadence" in g for g in r["gaps"]), r
    assert any("overdue planned slot 2026-W49" in g
               for g in r["gaps"]), r
    bad = summarize_cadence(
        pubs, [{"publication_ref": "nope", "week": "x",
                "status": "weird"}], today=date(2026, 12, 11))
    assert len(bad["broken"]) == 3, bad
    a = summarize_attribution(
        [{"state": "published", "campaign": None},
         {"state": "published", "campaign": "launch"}],
        [])
    assert a["campaign_missing"] == 1 and a["broken"] == [], a
    assert any("content_finance empty" in g for g in a["gaps"]), a
    a2 = summarize_attribution(
        [{"state": "published", "campaign": "  "}],
        [{"content_idea_id": None, "joins_rendition": False}])
    assert len(a2["broken"]) == 2, a2
    print("CONTENT_SYSTEM_SELFTEST OK fixtures=4")
    return 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cmd = args[0] if args else ""
    if cmd == "selftest":
        return selftest()
    if cmd == "cadence":
        pubs, slots = fetch_cadence()
        r = summarize_cadence(pubs, slots)
        for s in r["surfaces"]:
            print(f"{s['ref']}: cadence={s['cadence_per_week']}/wk "
                  f"slots_total={s['slots_total']} "
                  f"this_week={s['slots_this_week']} "
                  f"overdue_planned={s['overdue_planned']}")
        for g in r["gaps"]:
            print(f"gap: {g}")
        if r["broken"]:
            print(f"CONTENT_CADENCE_FAIL broken={r['broken']}")
            return 1
        print(f"CONTENT_CADENCE_OK week={r['week']} "
              f"surfaces={len(r['surfaces'])} gaps={len(r['gaps'])}")
        return 0
    if cmd == "attribution":
        rend, finance = fetch_attribution()
        r = summarize_attribution(rend, finance)
        print(f"published={r['published']} "
              f"campaign_missing={r['campaign_missing']} "
              f"finance_rows={r['finance_rows']} "
              f"finance_joined={r['finance_joined']}")
        for g in r["gaps"]:
            print(f"gap: {g}")
        if r["broken"]:
            print(f"CONTENT_ATTRIBUTION_FAIL broken={r['broken']}")
            return 1
        print(f"CONTENT_ATTRIBUTION_OK gaps={len(r['gaps'])}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
