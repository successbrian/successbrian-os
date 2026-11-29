#!/usr/bin/env python3
"""intel_rss_fetcher.py — registry-driven RSS leg of the daily
Intel capture (gap C7, QA 738).

# @docmap successbrian_os.ingest_leg

public.intel_sources holds 97 enabled sources (49 RSS, 19 GitHub,
12 Discord, others), but after the DB consolidation NO fetcher
serviced the registry: the only writer of last_fetched_at left in
the codebase was the freshness checker reading it, and
public.intel_items' newest row was 2026-09-08. The dealsdesk
intel_scraper (hardcoded feeds, separate store) is a different
pipeline and does not touch these tables.

This fetcher services the RSS leg — the registry's largest class:
  * selects enabled source_type='rss' sources that are due
    (last_fetched_at older than fetch_interval_minutes),
  * parses each feed (feedparser), inserts new entries into
    public.intel_items (dedupe on the url_hash unique key),
  * stamps last_fetched_at ONLY on a fetched-ok source (the
    2026-11-25 scraper rule) and records last_error on failure.
Non-RSS sources are reported as unserved, never silently stamped:
GitHub/Discord/YouTube legs are separate builds (see the C7 plan,
capture filed 2026-11-27).

Cron: every 6 hours (respects the registry's shortest common
intervals; QA 738 measures 7-day freshness):
  20 */6 * * * flock -n /tmp/intel-rss.lock \
    /usr/bin/python3 ~/successbrian-os/tools/intel_rss_fetcher.py \
    >> ~/logs/intel-rss-fetcher.log 2>&1

CLI: run (default) / --dry-run / --limit N
"""
import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import feedparser  # noqa: E402
import sbos_common  # noqa: E402

UA = "SuccessBrianOS intel_rss_fetcher/1.0"


def entry_content(entry):
    if entry.get("content"):
        return entry["content"][0].get("value", "")
    return entry.get("summary", "") or entry.get("description", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=60)
    args = ap.parse_args()
    due = sbos_common.pg_rows(
        """SELECT id, name, url, fetch_interval_minutes
           FROM public.intel_sources
           WHERE enabled AND source_type='rss'
             AND (last_fetched_at IS NULL
                  OR last_fetched_at < now()
                     - (fetch_interval_minutes || ' minutes')
                       ::interval)
           ORDER BY last_fetched_at NULLS FIRST LIMIT %s""",
        (args.limit,), dbname="ecosystem_central")
    unserved = sbos_common.pg_one(
        """SELECT count(*) FROM public.intel_sources
           WHERE enabled AND source_type <> 'rss'""",
        dbname="ecosystem_central")
    fetched = failed = inserted = 0
    for src in due:
        sid = src["id"] if isinstance(src, dict) else src[0]
        name = src["name"] if isinstance(src, dict) else src[1]
        url = src["url"] if isinstance(src, dict) else src[2]
        try:
            feed = feedparser.parse(url, agent=UA)
            if feed.bozo and not feed.entries:
                raise RuntimeError(
                    f"feed parse failed: {feed.bozo_exception}")
            new_here = 0
            for entry in feed.entries[:50]:
                link = entry.get("link")
                if not link:
                    continue
                url_hash = hashlib.sha256(
                    link.encode()).hexdigest()
                published = None
                if entry.get("published_parsed"):
                    published = datetime.fromtimestamp(
                        time.mktime(entry["published_parsed"]),
                        tz=timezone.utc)
                if args.dry_run:
                    new_here += 1
                    continue
                row = sbos_common.pg_one(
                    """INSERT INTO public.intel_items
                       (source_id, url, url_hash, title, content,
                        published_at, fetched_at, raw_json)
                       VALUES (%s,%s,%s,%s,%s,%s,now(),%s::jsonb)
                       ON CONFLICT (url_hash) DO NOTHING
                       RETURNING id""",
                    (sid, link, url_hash, entry.get("title", "")[:500],
                     entry_content(entry)[:20000], published,
                     json.dumps({"feed_title":
                                 feed.feed.get("title", "")})),
                    dbname="ecosystem_central")
                if row:
                    new_here += 1
            if not args.dry_run:
                sbos_common.pg_exec(
                    """UPDATE public.intel_sources
                       SET last_fetched_at=now(), last_error=NULL
                       WHERE id=%s""", (sid,),
                    dbname="ecosystem_central")
            fetched += 1
            inserted += new_here
            print(f"OK   {name}: {len(feed.entries)} entries, "
                  f"{new_here} new")
        except Exception as exc:
            failed += 1
            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
            if not args.dry_run:
                sbos_common.pg_exec(
                    """UPDATE public.intel_sources
                       SET last_error=%s WHERE id=%s""",
                    (f"{type(exc).__name__}: {exc}"[:500], sid),
                    dbname="ecosystem_central")
    print(f"INTEL_RSS_FETCH_OK fetched={fetched} failed={failed} "
          f"inserted={inserted} unserved_non_rss={unserved} "
          f"dry_run={args.dry_run}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
