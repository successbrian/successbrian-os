#!/usr/bin/env python3
"""content_analytics.py - B56 piece 10 (content-system s7 analytics joins).

Spec CONTENT_SYSTEM_SPEC.md section 6/7: analytics close the loop -
per-publication/rendition metrics, reach rows, and the
visits -> contacts -> revenue chain queryable per surface, with
content_finance as the attribution join (never a second ledger).

This piece is the read-only join report over what exists live:
  - campaignsdesk.publish_metric_snapshots (latest per publish_id:
    views/likes/comments from the metrics JSON)
  - successbrian_os.reach_daily_activity (latest day per
    platform/metric, is_measured carried through)
  - campaignsdesk.renditions (by state; campaign attribution gaps
    named, never counted as attributed)
  - public.content_finance (attribution rows; 0 rows is named
    "not measured yet", never reported as $0 revenue)
  - campaignsdesk.publications (active surfaces by platform)

Honesty rules, same family as the ranker/scheduler:
  - a missing leg of visits->contacts->revenue is NAMED missing;
    no leg is backfilled from another surface or assumed zero
  - medium/substack reach rows absent = named gap (spec section 6
    wants platform rows beside blog/contacts/email/links)
  - --check fails only on machinery/freshness (snapshot or reach
    latest older than 3 days), not on known attribution gaps -
    those stay visible in the report for the desk/review

Usage: content_analytics.py [--report] [--json]
       content_analytics.py --check
       content_analytics.py --selftest
"""
import json
import subprocess
import sys
from datetime import date

DB = ["psql", "-d", "ecosystem_central", "-At"]
FRESH_DAYS = 3
EXPECTED_REACH_PLATFORMS = ["blog", "contacts", "email", "links",
                            "medium", "substack"]


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch():
    snap = run(
        "select coalesce(json_agg(json_build_object("
        "'publish_id', publish_id, 'taken_at', taken_at::date, "
        "'views', coalesce((metrics->>'views')::int,0), "
        "'likes', coalesce((metrics->>'likes')::int,0), "
        "'comments', coalesce((metrics->>'comments')::int,0))), '[]') "
        "from (select distinct on (publish_id) * "
        "from campaignsdesk.publish_metric_snapshots "
        "order by publish_id, taken_at desc) s")
    reach = run(
        "select coalesce(json_agg(json_build_object("
        "'platform', platform, 'metric', metric, 'day', day_date, "
        "'value', value, 'is_measured', is_measured)), '[]') "
        "from (select distinct on (platform, metric) * "
        "from successbrian_os.reach_daily_activity "
        "order by platform, metric, day_date desc) r")
    rend = run(
        "select coalesce(json_agg(json_build_object("
        "'state', state, 'n', n, 'campaign_missing', cm)), '[]') "
        "from (select state, count(*) n, "
        "count(*) filter (where campaign is null or campaign='') cm "
        "from campaignsdesk.renditions group by state) x")
    fin = run(
        "select json_build_object('rows', count(*), "
        "'amount', coalesce(sum(amount),0)) from public.content_finance")
    pubs = run(
        "select coalesce(json_agg(json_build_object("
        "'platform', platform, 'status', status, 'n', n)), '[]') "
        "from (select platform, status, count(*) n "
        "from campaignsdesk.publications group by platform, status) p")
    return {
        "snapshots": json.loads(snap[0]) if snap else [],
        "reach": json.loads(reach[0]) if reach else [],
        "renditions": json.loads(rend[0]) if rend else [],
        "finance": json.loads(fin[0]) if fin else {"rows": 0, "amount": 0},
        "publications": json.loads(pubs[0]) if pubs else [],
    }


def summarize(data, today=None):
    """Pure summary: chain legs + named gaps, no I/O."""
    today = today or date.today()
    snaps = data["snapshots"]
    reach = {(r["platform"], r["metric"]): r for r in data["reach"]}
    gaps = []

    snap_latest = max((s["taken_at"] for s in snaps), default=None)
    reach_latest = max((r["day"] for r in data["reach"]), default=None)
    for p in EXPECTED_REACH_PLATFORMS:
        if not any(k[0] == p for k in reach):
            gaps.append(f"reach platform '{p}' has no rows "
                        f"(spec s6 wants it beside blog/contacts/"
                        f"email/links)")

    visits = reach.get(("blog", "post_views_total"))
    contacts = reach.get(("contacts", "captured"))
    fin = data["finance"]
    chain = {
        "visits": (visits["value"] if visits else None),
        "contacts": (contacts["value"] if contacts else None),
        "revenue_attribution_rows": fin["rows"],
    }
    if visits is None:
        gaps.append("visits leg missing: no blog/post_views_total reach row")
    elif visits["value"] is None or not visits.get("is_measured"):
        gaps.append("visits leg unmeasured: blog/post_views_total "
                    "row exists but value is null/is_measured=false")
    if contacts is None:
        gaps.append("contacts leg missing: no contacts/captured reach row")
    elif contacts["value"] is None or not contacts.get("is_measured"):
        gaps.append("contacts leg unmeasured: contacts/captured "
                    "row exists but value is null/is_measured=false")
    if fin["rows"] == 0:
        gaps.append("revenue leg not measured yet: content_finance "
                    "has 0 rows (attribution join unpopulated; "
                    "this is not $0 revenue)")

    rend_total = sum(r["n"] for r in data["renditions"])
    rend_missing = sum(r["campaign_missing"] for r in data["renditions"])
    published = sum(r["n"] for r in data["renditions"]
                    if r["state"] == "published")
    if rend_missing:
        gaps.append(f"campaign attribution missing on "
                    f"{rend_missing}/{rend_total} renditions")

    def stale(latest):
        if latest is None:
            return True
        y, m, d = (int(x) for x in str(latest)[:10].split("-"))
        return (today - date(y, m, d)).days > FRESH_DAYS

    return {
        "snapshot_publish_ids": len(snaps),
        "snapshot_views": sum(s["views"] for s in snaps),
        "snapshot_likes": sum(s["likes"] for s in snaps),
        "snapshot_comments": sum(s["comments"] for s in snaps),
        "snapshot_latest": snap_latest,
        "snapshot_stale": stale(snap_latest),
        "reach_latest": reach_latest,
        "reach_stale": stale(reach_latest),
        "reach_rows_latest": len(data["reach"]),
        "renditions_total": rend_total,
        "renditions_published": published,
        "renditions_campaign_missing": rend_missing,
        "publications_active": sum(p["n"] for p in data["publications"]
                                   if p["status"] == "active"),
        "chain": chain,
        "gaps": gaps,
    }


def report(data, s):
    lines = [
        f"CONTENT_ANALYTICS snapshots={s['snapshot_publish_ids']} "
        f"views={s['snapshot_views']} likes={s['snapshot_likes']} "
        f"comments={s['snapshot_comments']} "
        f"latest={s['snapshot_latest']}",
        f"reach latest={s['reach_latest']} "
        f"platform_metrics={s['reach_rows_latest']}",
        f"renditions total={s['renditions_total']} "
        f"published={s['renditions_published']} "
        f"campaign_missing={s['renditions_campaign_missing']}",
        f"publications_active={s['publications_active']}",
        f"chain visits={s['chain']['visits']} "
        f"contacts={s['chain']['contacts']} "
        f"revenue_attribution_rows="
        f"{s['chain']['revenue_attribution_rows']}",
    ]
    lines += [f"GAP {g}" for g in s["gaps"]]
    return lines


def selftest():
    fixture = {
        "snapshots": [
            {"publish_id": 1, "taken_at": "2026-12-11",
             "views": 10, "likes": 2, "comments": 1},
            {"publish_id": 2, "taken_at": "2026-12-10",
             "views": 5, "likes": 0, "comments": 0}],
        "reach": [
            {"platform": "blog", "metric": "post_views_total",
             "day": "2026-12-10", "value": 15, "is_measured": True},
            {"platform": "contacts", "metric": "captured",
             "day": "2026-12-10", "value": 3, "is_measured": True}],
        "renditions": [{"state": "published", "n": 2,
                        "campaign_missing": 2}],
        "finance": {"rows": 0, "amount": 0},
        "publications": [{"platform": "wix_blog", "status": "active",
                          "n": 2}],
    }
    s = summarize(fixture, today=date(2026, 12, 11))
    assert s["snapshot_views"] == 15 and s["snapshot_latest"] == "2026-12-11"
    assert not s["snapshot_stale"] and not s["reach_stale"]
    assert s["chain"] == {"visits": 15, "contacts": 3,
                          "revenue_attribution_rows": 0}
    assert any("medium" in g for g in s["gaps"])
    assert any("substack" in g for g in s["gaps"])
    assert any("not $0 revenue" in g for g in s["gaps"])
    assert any("2/2 renditions" in g for g in s["gaps"])
    # stale detection + missing legs named, never zero-filled
    empty = {"snapshots": [], "reach": [], "renditions": [],
             "finance": {"rows": 0, "amount": 0}, "publications": []}
    e = summarize(empty, today=date(2026, 12, 11))
    assert e["snapshot_stale"] and e["reach_stale"]
    assert e["chain"]["visits"] is None and e["chain"]["contacts"] is None
    assert any("visits leg missing" in g for g in e["gaps"])
    print("CONTENT_ANALYTICS_SELFTEST_OK gaps_named=1 stale=1 "
          "missing_legs_named=1")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    data = fetch()
    s = summarize(data)
    if "--json" in argv:
        print(json.dumps(s, indent=1, default=str))
        return 0
    for line in report(data, s):
        print(line)
    if "--check" in argv:
        bad = []
        if s["snapshot_stale"]:
            bad.append(f"snapshots stale latest={s['snapshot_latest']}")
        if s["reach_stale"]:
            bad.append(f"reach stale latest={s['reach_latest']}")
        if bad:
            print("CONTENT_ANALYTICS_FAIL " + "; ".join(bad))
            return 1
        print(f"CONTENT_ANALYTICS_OK gaps={len(s['gaps'])} "
              f"(named, not hidden)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
