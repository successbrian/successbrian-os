#!/usr/bin/env python3
"""Intel source freshness — is the daily Intel capture alive?

# @docmap successbrian_os.ingest_leg

Built 2026-11-17 (Brian: "improve our daily Intel capture") after
the D270 dig exposed the silent state of the source registry:
public.intel_sources held 97 registered sources and
public.intel_items 215 items, but the newest fetch was
2026-09-05 and the newest item 2026-09-08 — the daily capture
had been dead for ~10 weeks and nothing anywhere measured it.
This is the rulings-census pattern applied to intel: a standing
check whose whole job is that a dead pipeline is LOUD.

FAILS LOUDLY (exit 1, INTEL_SOURCE_FRESH_FAIL) when:
  * no enabled source in public.intel_sources has a
    last_fetched_at within the last 7 days, or
  * no row in public.intel_items is newer than 7 days.
Otherwise prints INTEL_SOURCE_FRESH_OK with the newest fetch
and item timestamps, so freshness is a visible measurement.

Companion to tools/intel_ingest_audit.py (capture-side failure
classes) and tools/ingest_freshness.py (Bridge capture leg).
Registered as a daily PM QA check on project sbos-ingest-leg.
"""

import sys

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
import sbos_common  # noqa: E402


def main():
    row = sbos_common.pg_one(
        "SELECT max(last_fetched_at) FROM public.intel_sources "
        "WHERE enabled", dbname="ecosystem_central")
    newest_fetch = row
    row = sbos_common.pg_one(
        "SELECT max(created_at) FROM public.intel_items",
        dbname="ecosystem_central")
    newest_item = row
    stale = sbos_common.pg_one(
        "SELECT count(*) FROM public.intel_sources WHERE enabled "
        "AND (last_fetched_at IS NULL OR last_fetched_at < "
        "now() - interval '7 days')", dbname="ecosystem_central")
    total = sbos_common.pg_one(
        "SELECT count(*) FROM public.intel_sources WHERE enabled",
        dbname="ecosystem_central")
    fresh = sbos_common.pg_one(
        "SELECT (newest_fetch > now() - interval '7 days') AND "
        "(newest_item > now() - interval '7 days') FROM "
        "(SELECT max(last_fetched_at) AS newest_fetch "
        "FROM public.intel_sources WHERE enabled) f, "
        "(SELECT max(created_at) AS newest_item "
        "FROM public.intel_items) i", dbname="ecosystem_central")
    print("sources: %s enabled, %s stale >7d; newest fetch %s; "
          "newest item %s"
          % (total, stale, newest_fetch, newest_item))
    if fresh:
        print("INTEL_SOURCE_FRESH_OK")
        return 0
    print("INTEL_SOURCE_FRESH_FAIL — daily Intel capture is not "
          "fetching its registered sources")
    return 1


if __name__ == "__main__":
    sys.exit(main())
