#!/usr/bin/env python3
"""Weekly gamma ping consolidation (Brian's ruling, 2026-11-12).

Gamma's heartbeat and idle bus polls write thousands of rows a
week into successbrian_os.logs. Once a week this folds every
such row older than 7 days into ONE summary row (component
'gamma_ping_rollup') whose details keep the week's facts —
counts by component and level, per-day counts, the distinct
warning messages with counts, and the longest silence gap —
then deletes the folded raw rows.

Fold scope (nothing else is touched):
  - component 'gamma_heartbeat' (any level; warnings survive as
    message counts in the summary details)
  - component 'gamma_bus_agent' rows whose message is exactly
    'no claimable events; queue empty' (idle polls; real job
    logs stay)
Rows from the last 7 days are never folded — liveness checks
(QA 567, the direct-line watch) read recent rows.

Usage: ping_rollup.py [--dry-run]
Prints one report line either way.
"""
import json
import sys

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
from sbos_common import connect  # noqa: E402

FOLD_WHERE = """
    source_agent = 'gamma'
    AND created_at < now() - interval '7 days'
    AND id <= %(snap)s
    AND (component = 'gamma_heartbeat'
         OR (component = 'gamma_bus_agent'
             AND message = 'no claimable events; queue empty'))
"""


def main():
    dry = "--dry-run" in sys.argv
    conn = connect()
    conn.autocommit = False
    cur = conn.cursor()
    cur.execute("SELECT max(id) FROM successbrian_os.logs")
    snap = cur.fetchone()[0]
    if snap is None:
        print("Ping rollup: no gamma log rows at all.")
        return
    cur.execute(
        f"SELECT count(*), min(created_at), max(created_at) "
        f"FROM successbrian_os.logs WHERE {FOLD_WHERE}", {"snap": snap})
    total, first_at, last_at = cur.fetchone()
    if not total:
        print("Ping rollup: nothing older than 7 days to fold.")
        conn.rollback()
        return
    cur.execute(
        f"SELECT component, log_level, count(*) FROM successbrian_os.logs "
        f"WHERE {FOLD_WHERE} GROUP BY 1, 2 ORDER BY 1, 2", {"snap": snap})
    by_component_level = [
        {"component": c, "level": l, "count": n} for c, l, n in cur.fetchall()]
    cur.execute(
        f"SELECT created_at::date, count(*) FROM successbrian_os.logs "
        f"WHERE {FOLD_WHERE} GROUP BY 1 ORDER BY 1", {"snap": snap})
    by_day = {str(d): n for d, n in cur.fetchall()}
    cur.execute(
        f"SELECT left(message, 120), count(*) FROM successbrian_os.logs "
        f"WHERE {FOLD_WHERE} AND component = 'gamma_heartbeat' "
        f"AND log_level <> 'info' GROUP BY 1 ORDER BY 2 DESC LIMIT 10",
        {"snap": snap})
    warnings = [{"message": m, "count": n} for m, n in cur.fetchall()]
    cur.execute(
        f"SELECT max(gap) FROM (SELECT created_at - lag(created_at) OVER "
        f"(ORDER BY created_at) AS gap FROM successbrian_os.logs "
        f"WHERE {FOLD_WHERE}) g", {"snap": snap})
    longest_gap_s = cur.fetchone()[0]
    details = {
        "span_start": str(first_at),
        "span_end": str(last_at),
        "rows_folded": total,
        "by_component_level": by_component_level,
        "by_day": by_day,
        "warning_messages": warnings,
        "longest_gap_seconds": (
            int(longest_gap_s.total_seconds()) if longest_gap_s else None),
        "rule": "Brian 2026-11-12: consolidate gamma pings weekly",
    }
    if dry:
        print(json.dumps(details, indent=1))
        conn.rollback()
        return
    cur.execute(
        "INSERT INTO successbrian_os.logs "
        "(source_agent, log_level, component, message, details, hostname) "
        "VALUES ('gamma', 'info', 'gamma_ping_rollup', %s, %s::jsonb, %s)",
        (f"Weekly gamma ping consolidation: {total} rows folded, "
         f"{first_at.date()} to {last_at.date()}",
         json.dumps(details), "alpha-rollup"))
    cur.execute(
        f"DELETE FROM successbrian_os.logs WHERE {FOLD_WHERE}",
        {"snap": snap})
    deleted = cur.rowcount
    conn.commit()
    gap_h = (details["longest_gap_seconds"] or 0) / 3600.0
    print(f"Ping rollup: folded {deleted} gamma ping rows into one weekly "
          f"entry ({first_at.date()} to {last_at.date()}); longest silence "
          f"in the span: {gap_h:.1f}h.")


if __name__ == "__main__":
    main()
