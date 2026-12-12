#!/usr/bin/env python3
"""planner_reconcile.py - B56 piece 15 (content-system s2 planner
reconciliation).

Spec CONTENT_SYSTEM_SPEC.md section 2: every source files into the
ONE planner (campaignsdesk.article_ideas). Live state has a second
planner-shaped table, successbrian_os.publication_planner (the
Substack planner moved to SBOS core 2026-11-12), whose rows carry
source_system/source_id back to article_ideas. Rows whose source
still exists in article_ideas are counted in BOTH planners; ideas
whose serves_ref names no campaignsdesk.publications registry ref
cannot be scheduled against a surface. Neither fact was visible in
one place.

This piece is the read-only reconciliation: it names the overlap,
the unmapped serves_refs, and the stage picture of both tables.
It moves, merges, and deletes nothing - which planner wins for an
overlapping row is a desk decision, not machinery.

  - --report / --json: both tables' counts by stage, planner rows
    by publication_ref, source overlap (double-counted rows),
    planner rows with no source, idea serves_refs with no registry
    match (with counts), ideas with NULL serves_ref.
  - --check: fails only on machinery drift this piece owns - a
    planner publication_ref absent from the publications registry,
    or two planner rows claiming the same source_id. Overlap and
    unmapped serves_refs are NAMED gaps, never counted reconciled,
    and never fail the machinery check (same honesty family as
    posting_paths / content_analytics).
  - --selftest: pure summarize() fixtures.

Usage: planner_reconcile.py [--report] [--json] [--check] [--selftest]
"""
import json
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At"]


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    ideas = run(
        "select coalesce(json_agg(json_build_object("
        "'id', id, 'stage', stage, 'serves_ref', serves_ref)), '[]') "
        "from campaignsdesk.article_ideas")
    planner = run(
        "select coalesce(json_agg(json_build_object("
        "'id', id, 'publication_ref', publication_ref, "
        "'stage', stage, 'source_id', source_id)), '[]') "
        "from successbrian_os.publication_planner")
    pubs = run(
        "select coalesce(json_agg(ref), '[]') "
        "from campaignsdesk.publications")
    return (json.loads(ideas[0]), json.loads(planner[0]),
            json.loads(pubs[0]))


def summarize(ideas, planner, pub_refs):
    pub_set = set(pub_refs)
    idea_ids = {i["id"] for i in ideas}
    idea_stages, planner_stages, planner_refs = {}, {}, {}
    for i in ideas:
        idea_stages[i["stage"]] = idea_stages.get(i["stage"], 0) + 1
    for p in planner:
        planner_stages[p["stage"]] = \
            planner_stages.get(p["stage"], 0) + 1
        planner_refs[p["publication_ref"]] = \
            planner_refs.get(p["publication_ref"], 0) + 1
    overlap = sorted(p["id"] for p in planner
                     if p["source_id"] in idea_ids)
    no_source = sorted(p["id"] for p in planner
                       if p["source_id"] is None)
    migrated_clean = sorted(
        p["id"] for p in planner
        if p["source_id"] is not None
        and p["source_id"] not in idea_ids)
    unmapped = {}
    null_ref = 0
    for i in ideas:
        if i["stage"] == "rejected":
            continue
        ref = i["serves_ref"]
        if ref is None:
            null_ref += 1
        elif ref not in pub_set:
            unmapped[ref] = unmapped.get(ref, 0) + 1
    gaps = []
    if overlap:
        gaps.append(
            f"{len(overlap)} planner rows double-counted: source "
            f"still in article_ideas (planner ids {overlap})")
    if no_source:
        gaps.append(
            f"{len(no_source)} planner rows carry no source_id "
            f"(ids {no_source}) - origin unrecorded")
    for ref in sorted(unmapped, key=lambda r: -unmapped[r]):
        gaps.append(
            f"serves_ref {ref}: {unmapped[ref]} live ideas, "
            f"no publications registry row")
    if null_ref:
        gaps.append(f"{null_ref} live ideas with NULL serves_ref")
    seen, dup_sources = set(), []
    for p in planner:
        if p["source_id"] is None:
            continue
        if p["source_id"] in seen:
            dup_sources.append(p["source_id"])
        seen.add(p["source_id"])
    for s_ in sorted(set(dup_sources)):
        gaps.append(
            f"planner source_id {s_} claimed by multiple planner "
            f"rows - which row wins is a desk decision")
    broken = [f"planner publication_ref {r} not in registry"
              for r in sorted(planner_refs) if r not in pub_set]
    return {
        "ideas_total": len(ideas), "idea_stages": idea_stages,
        "planner_total": len(planner),
        "planner_stages": planner_stages,
        "planner_refs": planner_refs,
        "overlap_ids": overlap, "no_source_ids": no_source,
        "migrated_clean_ids": migrated_clean,
        "unmapped_serves_refs": unmapped,
        "null_serves_ref_live": null_ref,
        "gaps": gaps, "broken": broken,
    }


def selftest():
    ideas = [
        {"id": 1, "stage": "idea", "serves_ref": "substack"},
        {"id": 2, "stage": "candidate", "serves_ref": "tv-blog"},
        {"id": 3, "stage": "rejected", "serves_ref": "tv-blog"},
        {"id": 4, "stage": "idea", "serves_ref": None},
    ]
    planner = [
        {"id": 10, "publication_ref": "substack", "stage": "idea",
         "source_id": 1},
        {"id": 11, "publication_ref": "substack", "stage": "idea",
         "source_id": 99},
        {"id": 12, "publication_ref": "substack", "stage": "idea",
         "source_id": None},
    ]
    r = summarize(ideas, planner, ["substack", "medium"])
    assert r["overlap_ids"] == [10], r
    assert r["migrated_clean_ids"] == [11], r
    assert r["no_source_ids"] == [12], r
    assert r["unmapped_serves_refs"] == {"tv-blog": 1}, r
    assert r["null_serves_ref_live"] == 1, r
    assert r["broken"] == [], r
    r2 = summarize(ideas, planner + [
        {"id": 13, "publication_ref": "nope", "stage": "idea",
         "source_id": 1}], ["substack"])
    assert len(r2["broken"]) == 1, r2
    assert any("source_id 1 claimed" in g for g in r2["gaps"]), r2
    print("PLANNER_RECONCILE_SELFTEST_OK fixtures=2")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    r = summarize(*fetch())
    if "--json" in args:
        print(json.dumps(r, indent=1))
    else:
        print(f"article_ideas={r['ideas_total']} "
              f"stages={r['idea_stages']}")
        print(f"publication_planner={r['planner_total']} "
              f"stages={r['planner_stages']} "
              f"refs={r['planner_refs']}")
        print(f"overlap_double_counted={len(r['overlap_ids'])} "
              f"migrated_clean={len(r['migrated_clean_ids'])} "
              f"no_source={len(r['no_source_ids'])}")
        for g in r["gaps"]:
            print(f"gap: {g}")
    if "--check" in args:
        if r["broken"]:
            print("PLANNER_RECONCILE_FAIL "
                  + "; ".join(r["broken"]))
            return 1
        print(f"PLANNER_RECONCILE_OK ideas={r['ideas_total']} "
              f"planner={r['planner_total']} "
              f"overlap={len(r['overlap_ids'])} "
              f"gaps={len(r['gaps'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
