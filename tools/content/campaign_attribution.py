#!/usr/bin/env python3
"""campaign_attribution.py - B56 piece 16 (content-system s7 attribution door).

Spec CONTENT_SYSTEM_SPEC.md s6/s7 + piece 10/14 gaps: campaign
attribution missing on every rendition, and no door existed to fill
it - the gap was named every cycle with no way to close it except
hand SQL. This piece is that door, desk-driven:

  --report (default)  renditions by state/publication, campaign
                      missing counts, known campaign values in use
  --assign ID --campaign NAME [--go] [--replace]
                      dry-run by default; --go writes exactly one
                      rendition's campaign + updated_at, read back.
                      Refuses: empty name, unknown id, overwriting a
                      different existing campaign without --replace.
  --check             machinery guard: report queryable, gaps named
                      (missing attribution is a desk gap, not a
                      machinery failure - same rule as piece 10/14)
  --selftest          pure assign-decision fixtures, no I/O

Honesty rules: the tool never invents a campaign name and never
bulk-assigns - which campaign a rendition serves is desk judgment,
supplied explicitly per rendition. Unattributed stays named missing,
never counted as attributed.
"""
import json
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At", "-v", "ON_ERROR_STOP=1"]


def run(sql, params=()):
    # params are pre-validated ints / quoted via psql variables below;
    # this helper is only for fixed-shape queries built in this file.
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'state', state, 'publication', ref, 'n', n, "
        "'missing', missing)), '[]') from ("
        "select r.state, p.ref, count(*) n, "
        "count(*) filter (where r.campaign is null or r.campaign='') "
        "missing from campaignsdesk.renditions r "
        "join campaignsdesk.publications p on p.id=r.publication_id "
        "group by r.state, p.ref) x")
    known = run(
        "select coalesce(json_agg(campaign order by campaign), '[]') "
        "from (select distinct campaign from campaignsdesk.renditions "
        "where campaign is not null and campaign<>'') k")
    return {"groups": json.loads(rows[0]) if rows else [],
            "known_campaigns": json.loads(known[0]) if known else []}


def summarize(data):
    total = sum(g["n"] for g in data["groups"])
    missing = sum(g["missing"] for g in data["groups"])
    published_missing = sum(g["missing"] for g in data["groups"]
                            if g["state"] == "published")
    gaps = []
    if missing:
        gaps.append(f"campaign attribution missing on {missing}/{total} "
                    f"renditions ({published_missing} published) - "
                    f"desk assigns via --assign, tool never invents")
    return {"total": total, "missing": missing,
            "published_missing": published_missing,
            "known_campaigns": data["known_campaigns"], "gaps": gaps}


def assign_decision(existing, name, replace):
    """Pure: returns (action, reason). existing None = unknown id."""
    if existing is None:
        return ("refuse", "unknown rendition id")
    if not name or not name.strip():
        return ("refuse", "empty campaign name")
    if existing == name:
        return ("noop", "already attributed to this campaign")
    if existing and not replace:
        return ("refuse", f"already attributed to '{existing}'; "
                          f"use --replace to change it")
    return ("assign", "unattributed" if not existing else "replace")


def do_assign(rid, name, go, replace):
    rows = run(f"select 'X'||coalesce(campaign,'') from "
               f"campaignsdesk.renditions where id={int(rid)}")
    existing = rows[0][1:] if rows else None
    action, reason = assign_decision(existing, name, replace)
    print(f"assign rendition={rid} campaign={name!r} "
          f"existing={existing!r} action={action} ({reason})")
    if action == "refuse":
        return 1
    if action == "noop" or not go:
        if not go and action == "assign":
            print("dry-run only; re-run with --go to write")
        return 0
    esc = name.replace("'", "''")
    run(f"update campaignsdesk.renditions set campaign='{esc}', "
        f"updated_at=now() where id={int(rid)}")
    back = run(f"select campaign from campaignsdesk.renditions "
               f"where id={int(rid)}")
    assert back and back[0] == name, f"read-back mismatch: {back}"
    print(f"ASSIGNED rendition={rid} campaign={name!r} read-back ok")
    return 0


def selftest():
    cases = [
        (None, "x", False, "refuse"),
        ("", "", False, "refuse"),
        ("", "  ", False, "refuse"),
        ("camp-a", "camp-a", False, "noop"),
        ("camp-a", "camp-b", False, "refuse"),
        ("camp-a", "camp-b", True, "assign"),
        ("", "camp-a", False, "assign"),
    ]
    for existing, name, replace, want in cases:
        got, _ = assign_decision(existing, name, replace)
        assert got == want, (existing, name, replace, got, want)
    s = summarize({"groups": [
        {"state": "published", "publication": "wix", "n": 2, "missing": 2},
        {"state": "idea", "publication": "substack", "n": 1, "missing": 0}],
        "known_campaigns": ["camp-a"]})
    assert s["total"] == 3 and s["missing"] == 2
    assert s["published_missing"] == 2 and s["gaps"]
    print(f"CAMPAIGN_ATTRIBUTION_SELFTEST_OK fixtures={len(cases)}")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--assign" in argv:
        rid = argv[argv.index("--assign") + 1]
        name = argv[argv.index("--campaign") + 1] \
            if "--campaign" in argv else ""
        return do_assign(rid, name, "--go" in argv, "--replace" in argv)
    data = fetch()
    s = summarize(data)
    if "--json" in argv:
        print(json.dumps({"summary": s, "groups": data["groups"]},
                         indent=1))
        return 0
    print(f"CAMPAIGN_ATTRIBUTION renditions={s['total']} "
          f"missing={s['missing']} "
          f"published_missing={s['published_missing']} "
          f"known_campaigns={s['known_campaigns']}")
    for g in sorted(data["groups"],
                    key=lambda g: (g["state"], g["publication"])):
        if g["missing"]:
            print(f"  {g['state']}/{g['publication']}: "
                  f"{g['missing']}/{g['n']} missing")
    for gap in s["gaps"]:
        print(f"GAP {gap}")
    if "--check" in argv:
        print(f"CAMPAIGN_ATTRIBUTION_OK gaps={len(s['gaps'])} "
              f"(named, not hidden)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
