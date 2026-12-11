#!/usr/bin/env python3
"""content_inventory.py - B56 piece 1 (content-system s1 inventory joins).

Read-only live inventory of the content spine that already exists
(CONTENT_SYSTEM_SPEC.md section 1), so s2 (data model) builds on
measured joins and named gaps, not on the spec's 2026-11-28 counts.
Writes nothing, publishes nothing, invents nothing: a NULL url or
cadence is reported as a gap, never filled in.

Sources (all read-only):
- campaignsdesk.publications / renditions / article_ideas /
  article_slots
- successbrian_os.publication_planner (the second planner surface
  s1 must reconcile), campaigns, reach_daily_activity
- public.content_finance (attribution join, designed, unused)
- atlas.nodes asset nodes for the Medium/Substack publications
  (spec section 1 left these UNVERIFIED; this tool verifies)

Usage: content_inventory.py [--summary] [--json] [--selftest]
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


def _int(sql):
    rows = run(sql)
    return int(rows[0]) if rows else 0


def _pairs(sql):
    out = {}
    for r in run(sql):
        k, _, v = r.rpartition("|")
        out[k] = int(v)
    return out


def inventory():
    pubs_total = _int("select count(*) from campaignsdesk.publications")
    pubs_by_platform = _pairs(
        "select platform||'|'||count(*) from campaignsdesk.publications "
        "group by platform order by count(*) desc")
    surfaces = {}
    for r in run(
            "select ref||'|'||platform||'|'||coalesce(url,'NULL')||'|'||"
            "coalesce(cadence_per_week::text,'NULL')||'|'||status||'|'||"
            "coalesce(markets_ref,'NULL') "
            "from campaignsdesk.publications "
            "where platform in ('medium','substack') order by platform"):
        ref, platform, url, cadence, status, markets = r.split("|")
        surfaces[platform] = {
            "ref": ref, "url": None if url == "NULL" else url,
            "cadence_per_week": (None if cadence == "NULL"
                                 else float(cadence)),
            "status": status,
            "markets_ref": None if markets == "NULL" else markets,
        }
    rend_total = _int("select count(*) from campaignsdesk.renditions")
    rend_by_state = _pairs(
        "select state||'|'||count(*) from campaignsdesk.renditions "
        "group by state order by count(*) desc")
    rend_campaign = _int(
        "select count(campaign) from campaignsdesk.renditions")
    rend_calendar = _int(
        "select count(calendar_event_id) from campaignsdesk.renditions")
    ideas = _int("select count(*) from campaignsdesk.article_ideas")
    ideas_by_stage = _pairs(
        "select stage||'|'||count(*) from campaignsdesk.article_ideas "
        "group by stage order by count(*) desc")
    planner = _int(
        "select count(*) from successbrian_os.publication_planner")
    planner_by_stage = _pairs(
        "select stage||'|'||count(*) "
        "from successbrian_os.publication_planner "
        "group by stage order by count(*) desc")
    slots = _int("select count(*) from campaignsdesk.article_slots")
    finance = _int("select count(*) from public.content_finance")
    campaigns = _int("select count(*) from successbrian_os.campaigns")
    reach_rows = _int(
        "select count(*) from successbrian_os.reach_daily_activity")
    reach_latest = run(
        "select coalesce(max(day_date)::text,'none') "
        "from successbrian_os.reach_daily_activity")[0]
    atlas_assets = run(
        "select node_key from atlas.nodes where node_key like 'asset:%' "
        "and (node_key ilike '%medium%' or node_key ilike '%substack%') "
        "order by node_key")

    gaps = []
    for platform in ("medium", "substack"):
        s = surfaces.get(platform)
        if s is None:
            gaps.append(f"{platform}: no publications registry row")
            continue
        if s["url"] is None:
            gaps.append(f"{platform}: registry url NULL")
        if s["cadence_per_week"] is None:
            gaps.append(f"{platform}: cadence_per_week NULL")
        if s["markets_ref"] is None:
            gaps.append(f"{platform}: markets_ref NULL "
                        "(asset not joined to what it markets)")
    if not atlas_assets:
        gaps.append("atlas: no asset: nodes for medium/substack "
                    "(spec s1 unverified item, now verified absent)")
    if rend_total and rend_campaign == 0:
        gaps.append(f"renditions: campaign attribution 0/{rend_total}")
    if slots == 0:
        gaps.append("article_slots: 0 rows (scheduling seed unused)")
    if finance == 0:
        gaps.append("content_finance: 0 rows (attribution join unused)")
    if campaigns == 0:
        gaps.append("successbrian_os.campaigns: 0 rows "
                    "(no campaign declares a content need)")
    if ideas and planner:
        gaps.append(f"two planner surfaces: article_ideas={ideas} vs "
                    f"publication_planner={planner} "
                    "(s1 reconciliation owed)")

    return {
        "publications_total": pubs_total,
        "publications_by_platform": pubs_by_platform,
        "surfaces": surfaces,
        "renditions_total": rend_total,
        "renditions_by_state": rend_by_state,
        "renditions_with_campaign": rend_campaign,
        "renditions_with_calendar_event": rend_calendar,
        "article_ideas": ideas,
        "article_ideas_by_stage": ideas_by_stage,
        "publication_planner": planner,
        "publication_planner_by_stage": planner_by_stage,
        "article_slots": slots,
        "content_finance_rows": finance,
        "campaigns_rows": campaigns,
        "reach_daily_rows": reach_rows,
        "reach_daily_latest": reach_latest,
        "atlas_asset_nodes_medium_substack": atlas_assets,
        "gaps": gaps,
    }


def summary(inv):
    lines = [
        f"publications {inv['publications_total']} "
        f"{inv['publications_by_platform']}",
    ]
    for platform in ("medium", "substack"):
        s = inv["surfaces"].get(platform)
        lines.append(f"{platform}: {s}" if s else f"{platform}: MISSING")
    lines += [
        f"renditions {inv['renditions_total']} "
        f"{inv['renditions_by_state']} "
        f"campaign={inv['renditions_with_campaign']} "
        f"calendar={inv['renditions_with_calendar_event']}",
        f"article_ideas {inv['article_ideas']} "
        f"{inv['article_ideas_by_stage']}",
        f"publication_planner {inv['publication_planner']} "
        f"{inv['publication_planner_by_stage']}",
        f"article_slots {inv['article_slots']} "
        f"content_finance {inv['content_finance_rows']} "
        f"campaigns {inv['campaigns_rows']}",
        f"reach_daily {inv['reach_daily_rows']} rows "
        f"latest {inv['reach_daily_latest']}",
        f"atlas asset nodes (medium/substack): "
        f"{inv['atlas_asset_nodes_medium_substack'] or 'none'}",
        f"gaps ({len(inv['gaps'])}):",
    ]
    lines += [f"  - {g}" for g in inv["gaps"]]
    return "\n".join(lines)


def selftest():
    inv = inventory()
    assert inv["publications_total"] == sum(
        inv["publications_by_platform"].values()), "platform sum"
    assert inv["renditions_total"] == sum(
        inv["renditions_by_state"].values()), "rendition state sum"
    assert inv["publications_by_platform"].get("medium") == 1, "medium row"
    assert inv["publications_by_platform"].get("substack") == 1, \
        "substack row"
    assert inv["article_ideas"] == sum(
        inv["article_ideas_by_stage"].values()), "idea stage sum"
    assert inv["publication_planner"] == sum(
        inv["publication_planner_by_stage"].values()), "planner stage sum"
    # Gaps must be derived, not asserted: every gap names its source.
    assert all(":" in g for g in inv["gaps"]), "gap shape"
    print(summary(inv))
    print("CONTENT_INVENTORY_OK")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    inv = inventory()
    if "--json" in argv:
        print(json.dumps(inv, indent=1, sort_keys=True))
    else:
        print(summary(inv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
