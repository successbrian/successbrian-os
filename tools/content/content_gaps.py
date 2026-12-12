#!/usr/bin/env python3
"""content_gaps.py - B56 piece 19 (content-system remaining-gaps rollup).

Pieces 1-18 built the doors; each named its own gap in its own
report, and the queue REMAINING line carried the union in prose.
This piece makes the union machine-readable: one read-only rollup
of every remaining desk action in the content chain, each with its
live count and the exact door command that closes it.

  --report (default)  gaps with counts + door commands; a gap at
                      zero is reported closed, never omitted
  --check             machinery guard: rollup queryable and every
                      gap carries a door (open desk gaps are not
                      a machinery failure - piece 10/14 rule)
  --selftest          pure summarize fixtures, no I/O

Honesty rules: read-only. It records nothing, assigns nothing,
imports nothing - closing a gap stays a desk action through the
named door, one real fact at a time.
"""
import json
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At", "-v", "ON_ERROR_STOP=1"]
REACH_EXPECTED = ["blog", "contacts", "email", "links", "medium",
                  "substack"]


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    rows = run(
        "select json_build_object("
        "'campaign_missing', (select count(*) from campaignsdesk.renditions"
        "  where campaign is null or campaign=''),"
        "'renditions', (select count(*) from campaignsdesk.renditions),"
        "'finance_rows', (select count(*) from public.content_finance),"
        "'subscription_rows', (select count(*)"
        "  from successbrian_os.subscription_registry),"
        "'slots', (select count(*) from campaignsdesk.article_slots),"
        "'ideas_null_serves', (select count(*)"
        "  from campaignsdesk.article_ideas where serves_ref is null),"
        "'reach_platforms', (select coalesce(json_agg(distinct platform),"
        "  '[]') from successbrian_os.reach_daily_activity))")
    return json.loads(rows[0])


def summarize(d):
    gaps = []

    def add(name, count, door):
        gaps.append({"gap": name, "count": count, "door": door,
                     "state": "open" if count else "closed"})

    add("renditions_missing_campaign", d["campaign_missing"],
        "campaign_attribution.py --assign ID --campaign NAME --go")
    add("content_finance_empty", 0 if d["finance_rows"] else 1,
        "content_finance.py --record ... --go (first real cost row)")
    add("subscription_registry_empty",
        0 if d["subscription_rows"] else 1,
        "subscription_registry.py (first real surface import)")
    add("article_slots_never_applied", 0 if d["slots"] else 1,
        "content_scheduler.py --apply (desk action, then calendar sync)")
    add("ideas_missing_serves_ref", d["ideas_null_serves"],
        "desk placement in article_ideas (content_dedupe.py --gaps)")
    absent = [p for p in REACH_EXPECTED
              if p not in d.get("reach_platforms", [])]
    add("reach_platforms_absent", len(absent),
        "reach_measurement.py --record --platform %s ... --go"
        % (",".join(absent) or "none"))
    return gaps


def report():
    d = fetch()
    gaps = summarize(d)
    for g in gaps:
        print(f"{g['state']:6} {g['gap']} count={g['count']} "
              f"door: {g['door']}")
    open_n = sum(1 for g in gaps if g["state"] == "open")
    print(f"CONTENT_GAPS open={open_n}/{len(gaps)} "
          f"renditions={d['renditions']} finance={d['finance_rows']} "
          f"subs={d['subscription_rows']} slots={d['slots']}")
    return gaps


def selftest():
    base = {"campaign_missing": 47, "renditions": 47, "finance_rows": 0,
            "subscription_rows": 0, "slots": 0, "ideas_null_serves": 3,
            "reach_platforms": ["blog", "contacts", "email", "links"]}
    g = summarize(base)
    assert len(g) == 6 and all(x["state"] == "open" for x in g)
    assert g[-1]["count"] == 2 and "medium,substack" in g[-1]["door"]
    done = {"campaign_missing": 0, "renditions": 47, "finance_rows": 5,
            "subscription_rows": 9, "slots": 4, "ideas_null_serves": 0,
            "reach_platforms": REACH_EXPECTED}
    g2 = summarize(done)
    assert all(x["state"] == "closed" for x in g2)
    assert all(x["door"] for x in g + g2)
    print("CONTENT_GAPS_OK fixtures=3")
    return 0


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "--report"
    if arg == "--selftest":
        sys.exit(selftest())
    elif arg == "--check":
        gaps = report()
        assert all(g["door"] for g in gaps)
        print("CONTENT_GAPS_CHECK_OK")
    elif arg == "--report":
        report()
    else:
        print(__doc__)
        sys.exit(2)
