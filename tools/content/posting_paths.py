#!/usr/bin/env python3
"""posting_paths.py - B56 piece 13 (content-system s6 posting paths).

Spec CONTENT_SYSTEM_SPEC.md section 5 states an honest automation
level per surface: no surface is described as automatable that is
not, and release gates are untouched - this system manages and
schedules, it does not widen what may be sent or published.

This piece makes that table machine-readable and joins it to live
state (campaignsdesk.publications registry + renditions), so a
review can see, per surface: the ruled level/path/gate, which
registry rows carry it, and what rendition states actually exist.
It never posts, publishes, or sends anything.

  - --report / --json: per-surface picture + named gaps (surface
    with no active registry row, active registry refs no spec
    surface claims, renditions still at idea/planned state).
  - --check: fails only on machinery drift this piece owns - a
    spec surface with zero registry rows at all (mapping broken).
    Gaps are NAMED, never counted as ready, and never fail the
    machinery check: they are desk/Brian actions (activate a
    surface, place renditions), same honesty family as
    content_analytics / substack_readiness.
  - --selftest: pure summarize() fixtures.

Usage: posting_paths.py [--report] [--json] [--check] [--selftest]
"""
import json
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At"]

# Spec section 5 table, verbatim levels/paths. ref_match: registry
# refs (exact or prefix ending in '-') carrying the surface.
SURFACES = [
    {"surface": "wix_blogs", "level": "desk_pipeline",
     "path": "existing desk pipeline; desk gates apply",
     "refs": ["wix-", "blog-"]},
    {"surface": "medium", "level": "draft_prep_assisted",
     "path": "editor/import posting; canonical to Wix; "
             "legacy-token upgrade only if spec 9.2 resolves yes",
     "refs": ["medium"]},
    {"surface": "substack", "level": "draft_prep_assisted",
     "path": "desk prepares newsletter version; scheduled in "
             "Brian's editor session; no cookie tooling, ever; "
             "post-no-email default (Brian 2026-12-11)",
     "refs": ["substack"]},
    {"surface": "hiro_audio", "level": "rendition_prep_assisted",
     "path": "audio_version renditions; nurture leg as well",
     "refs": ["hiro"]},
    {"surface": "social", "level": "drafted_renditions_gated",
     "path": "drafted social_post / briefed image_set renditions "
             "through existing connectors/gates",
     "refs": ["facebook-", "instagram", "threads", "linkedin"]},
    {"surface": "video", "level": "existing_flagship_pipeline",
     "path": "TV pipeline runs are the seed; derivatives "
             "inherit slots",
     "refs": ["youtube"]},
]

# Active registry refs that are not posting surfaces in spec 5
# (nurture/funnel legs); named, not silently dropped.
NON_POSTING_KNOWN = {"email-systeme", "flexifunnels"}


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    pubs = run(
        "select coalesce(json_agg(json_build_object("
        "'ref', ref, 'status', status)), '[]') "
        "from campaignsdesk.publications")
    rend = run(
        "select coalesce(json_agg(json_build_object("
        "'ref', ref, 'format', format, 'state', state, 'n', n)), '[]') "
        "from (select p.ref, r.format, r.state, count(*) n "
        "from campaignsdesk.renditions r "
        "join campaignsdesk.publications p on p.id=r.publication_id "
        "group by p.ref, r.format, r.state) x")
    return json.loads(pubs[0]), json.loads(rend[0])


def _matches(ref, patterns):
    return any(ref == p or (p.endswith("-") and ref.startswith(p))
               for p in patterns)


def summarize(pubs, rend):
    surfaces, gaps, claimed = [], [], set()
    for s in SURFACES:
        rows = [p for p in pubs if _matches(p["ref"], s["refs"])]
        claimed.update(p["ref"] for p in rows)
        active = [p["ref"] for p in rows if p["status"] == "active"]
        states = {}
        for r in rend:
            if _matches(r["ref"], s["refs"]):
                states[r["state"]] = states.get(r["state"], 0) + r["n"]
        surfaces.append({**s, "registry_rows": len(rows),
                         "active_refs": sorted(active),
                         "rendition_states": states})
        if not rows:
            gaps.append(f"{s['surface']}: no registry rows "
                        f"(mapping broken)")
        elif not active:
            gaps.append(f"{s['surface']}: no active registry row "
                        f"({len(rows)} planned)")
        early = states.get("idea", 0) + states.get("planned", 0)
        if early and not states.get("published"):
            gaps.append(f"{s['surface']}: {early} renditions at "
                        f"idea/planned, none published")
    unclaimed = sorted(p["ref"] for p in pubs
                       if p["status"] == "active"
                       and p["ref"] not in claimed)
    for ref in unclaimed:
        kind = ("known non-posting leg" if ref in NON_POSTING_KNOWN
                else "no spec surface claims it")
        gaps.append(f"active registry ref {ref}: {kind}")
    broken = [s["surface"] for s in surfaces
              if s["registry_rows"] == 0]
    return {"surfaces": surfaces, "gaps": gaps, "broken": broken}


def selftest():
    pubs = [{"ref": "wix-sbos", "status": "active"},
            {"ref": "medium", "status": "active"},
            {"ref": "substack", "status": "active"},
            {"ref": "hiro", "status": "planned"},
            {"ref": "instagram", "status": "active"},
            {"ref": "youtube", "status": "planned"},
            {"ref": "email-systeme", "status": "active"}]
    rend = [{"ref": "wix-sbos", "format": "article",
             "state": "published", "n": 26},
            {"ref": "medium", "format": "article",
             "state": "idea", "n": 3}]
    r = summarize(pubs, rend)
    assert r["broken"] == [], r
    assert any("hiro_audio: no active" in g for g in r["gaps"]), r
    assert any("medium: 3 renditions" in g for g in r["gaps"]), r
    assert any("email-systeme: known" in g for g in r["gaps"]), r
    r2 = summarize([p for p in pubs if p["ref"] != "youtube"], rend)
    assert r2["broken"] == ["video"], r2
    print("POSTING_PATHS_SELFTEST_OK fixtures=2")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    pubs, rend = fetch()
    r = summarize(pubs, rend)
    if "--json" in args:
        print(json.dumps(r, indent=1))
    else:
        for s in r["surfaces"]:
            print(f"{s['surface']}: level={s['level']} "
                  f"registry={s['registry_rows']} "
                  f"active={','.join(s['active_refs']) or 'none'} "
                  f"renditions={s['rendition_states'] or 'none'}")
            print(f"  path: {s['path']}")
        for g in r["gaps"]:
            print(f"gap: {g}")
    if "--check" in args:
        if r["broken"]:
            print(f"POSTING_PATHS_FAIL broken={','.join(r['broken'])}")
            return 1
        print(f"POSTING_PATHS_OK surfaces={len(r['surfaces'])} "
              f"gaps={len(r['gaps'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
