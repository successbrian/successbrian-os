#!/usr/bin/env python3
"""Lyra's hourly wrap-up — her own pulse into her own table.

Brian's ruling, 2026-12-08 23:37 CST (voice call): "Yes, she should
post her own I'm here to her own table." This completes the design
proposed 2026-10-25 (Lyra's own hourly wrap-up, hedged "maybe" that
day, unruled until tonight): Lyra posts ONE wrap-up row per hour
into successbrian_os.clerk_checkins — her own common table — under
source 'lyra-wrapup', summarizing the hour she just watched:

  * which sources reported, and how much;
  * production totals the rows carry (tasks_created, captures_in);
  * exceptions: machinery-class failures by cause code (the pulses
    Fix 6 of the 2026-12-08 pm-failure stack started filing),
    failed runs (nonzero exit_code / failed counts in metrics),
    and rhythmic publishers that went quiet;
  * or an explicit "exceptions: none".

The wrap-up is her attestation — the watcher becomes watchable.
Under the mutual-watch ruling (2026-10-25) Altair looks for Lyra's
pulse; a MISSING wrap-up is now itself a signal.

The summary is computed from the actual clerk_checkins rows of the
previous full clock hour. An hour with zero rows says exactly
that — the empty hour IS the exception. Never a hollow all-ok.

Home: hourly system cron via cron_wrap.sh (slug lyra-wrapup) at :05,
the same choke point every other system-cron publisher uses; the
script itself is deterministic (no model in the loop) because an
attestation must be arithmetic, not prose. Her agent seat keeps
the 15-minute health check and the judgment work.

    lyra_wrapup.py            compute + pulse the wrap-up
    lyra_wrapup.py --dry-run  compute + print, file nothing
    lyra_wrapup.py --selftest dry-run + window/missing-hour assertions
    lyra_wrapup.py --check [--hours N]
                              verify every one of the last N completed
                              clock hours (default 24) holds a wrap-up
                              row; a missed hour is named and exits 1
                              (B58: the absence must be visible, QA-
                              checked hourly, not just inferable)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbos_common as sc  # noqa: E402

SOURCE = "lyra-wrapup"
QUIET_MIN_PRIOR_ROWS = 3  # a publisher counts as rhythmic at 3+/hour
MAX_LISTED = 10           # message lists cap; full data rides metrics


def _window():
    """Previous full clock hour [start, end) in the DB's timezone."""
    rows = sc.pg_rows(
        """SELECT date_trunc('hour', now()) - interval '1 hour',
                  date_trunc('hour', now()),
                  to_char(date_trunc('hour', now()) - interval '1 hour',
                          'YYYY-MM-DD HH24:MI TZ'),
                  to_char(date_trunc('hour', now()), 'HH24:MI TZ')""")
    return rows[0]  # (start, end, start_label, end_label)


def compute_summary():
    start, end, start_label, end_label = _window()

    per_source = sc.pg_rows(
        """SELECT source, count(*),
                  coalesce(sum(tasks_created), 0),
                  coalesce(sum(captures_in), 0)
             FROM successbrian_os.clerk_checkins
            WHERE created_at >= %s AND created_at < %s
              AND source <> %s
            GROUP BY source ORDER BY count(*) DESC, source""",
        (start, end, SOURCE))
    sources = {r[0]: int(r[1]) for r in per_source}
    total_rows = sum(sources.values())
    tasks_created = sum(int(r[2]) for r in per_source)
    captures_in = sum(int(r[3]) for r in per_source)

    machinery = dict(sc.pg_rows(
        """SELECT metrics->>'cause', count(*)
             FROM successbrian_os.clerk_checkins
            WHERE created_at >= %s AND created_at < %s
              AND metrics->>'class' = 'machinery'
            GROUP BY 1 ORDER BY 2 DESC""", (start, end)))
    machinery = {k: int(v) for k, v in machinery.items()}

    failed_rows = sc.pg_rows(
        """SELECT source, metrics->>'exit_code', metrics->>'failed'
             FROM successbrian_os.clerk_checkins
            WHERE created_at >= %s AND created_at < %s
              AND source <> %s
              AND ((metrics->>'exit_code') ~ '^-?[0-9]+$'
                   AND (metrics->>'exit_code')::int <> 0
                   OR (metrics->>'failed') ~ '^[0-9]+$'
                   AND (metrics->>'failed')::int > 0)
            ORDER BY source""", (start, end, SOURCE))
    failed_by_source = {}
    for src, exit_code, failed_n in failed_rows:
        n = 0
        if exit_code is not None and int(exit_code) != 0:
            n += 1  # one failed run (cron_wrap exit_code shape)
        if failed_n is not None and int(failed_n) > 0:
            n += int(failed_n)  # sweeper shape: jobs failed in the sweep
        if n:
            failed_by_source[src] = failed_by_source.get(src, 0) + n
    failed_runs = [f"{s} x{n}" for s, n in
                   sorted(failed_by_source.items(),
                          key=lambda kv: -kv[1])]

    prior = {r[0] for r in sc.pg_rows(
        """SELECT source FROM successbrian_os.clerk_checkins
            WHERE created_at >= %s - interval '1 hour'
              AND created_at < %s AND source <> %s
            GROUP BY source HAVING count(*) >= %s""",
        (start, start, SOURCE, QUIET_MIN_PRIOR_ROWS))}
    went_quiet = sorted(prior - set(sources))

    exceptions = []
    if total_rows == 0:
        exceptions.append("NO rows landed this hour — the table was silent")
    for cause, n in machinery.items():
        exceptions.append(f"machinery failures: {cause} x{n}")
    if failed_runs:
        exceptions.append("failed runs: " + ", ".join(
            failed_runs[:MAX_LISTED]) + (
            f" (+{len(failed_runs) - MAX_LISTED} more)"
            if len(failed_runs) > MAX_LISTED else ""))
    if went_quiet:
        exceptions.append("went quiet: " + ", ".join(
            went_quiet[:MAX_LISTED]) + (
            f" (+{len(went_quiet) - MAX_LISTED} more)"
            if len(went_quiet) > MAX_LISTED else ""))

    top = ", ".join(f"{s} {n}" for s, n in
                    list(sources.items())[:MAX_LISTED])
    if len(sources) > MAX_LISTED:
        top += f" (+{len(sources) - MAX_LISTED} more sources)"
    message = (
        f"Lyra wrap-up {start_label} - {end_label}: "
        f"{total_rows} rows from {len(sources)} sources"
        + (f" [{top}]" if sources else "")
        + f"; production: {tasks_created} tasks created, "
          f"{captures_in} captures in"
        + "; exceptions: "
        + ("; ".join(exceptions) if exceptions else "none"))

    metrics = {
        "kind": "lyra_hourly_wrapup",
        "window_start": str(start),
        "window_end": str(end),
        "total_rows": total_rows,
        "sources": sources,
        "tasks_created": tasks_created,
        "captures_in": captures_in,
        "machinery_failures": machinery,
        "failed_runs": failed_runs,
        "went_quiet": went_quiet,
        "exception_count": len(exceptions),
    }
    return message, metrics


def missing_buckets(expected, present):
    """Pure: expected hour-bucket labels with no wrap-up row."""
    return [b for b in expected if b not in present]


def check(hours=24):
    """Last `hours` completed clock-hour buckets each hold >=1 row.

    The cron lands at :05 for the previous hour, so the current
    (incomplete) bucket is never expected; the newest expected bucket
    is the previous clock hour. Returns (ok, missing, present_count).
    """
    rows = sc.pg_rows(
        """SELECT to_char(date_trunc('hour', now()) - (g || ' hours')::interval,
                          'YYYY-MM-DD HH24:MI TZ')
             FROM generate_series(1, %s) AS g ORDER BY g DESC""",
        (hours,))
    expected = [r[0] for r in rows]
    rows = sc.pg_rows(
        """SELECT DISTINCT to_char(date_trunc('hour', created_at),
                                   'YYYY-MM-DD HH24:MI TZ')
             FROM successbrian_os.clerk_checkins
            WHERE source = %s
              AND created_at >= date_trunc('hour', now())
                                - (%s || ' hours')::interval
              AND created_at < date_trunc('hour', now())""",
        (SOURCE, hours))
    present = {r[0] for r in rows}
    missing = missing_buckets(expected, present)
    return (not missing), missing, len(expected) - len(missing)


def main() -> int:
    if "--check" in sys.argv:
        hours = 24
        if "--hours" in sys.argv:
            hours = int(sys.argv[sys.argv.index("--hours") + 1])
        ok, missing, present_n = check(hours)
        if ok:
            print(f"LYRA_WRAPUP_OK hours={hours} present={present_n}")
            return 0
        print(f"LYRA_WRAPUP_MISSING hours={hours} present={present_n} "
              f"missing={','.join(missing)}")
        return 1
    dry = "--dry-run" in sys.argv or "--selftest" in sys.argv
    message, metrics = compute_summary()
    if "--selftest" in sys.argv:
        assert metrics["window_start"] < metrics["window_end"], metrics
        assert metrics["total_rows"] == sum(
            metrics["sources"].values()), metrics
        # Missing-hour detection bites on a synthetic gap.
        assert missing_buckets(["a", "b", "c"], {"a", "c"}) == ["b"]
        assert missing_buckets(["a"], {"a"}) == []
        ok, missing, present_n = check(24)
        assert ok, f"wrap-up gaps in last 24h: {missing}"
        print(f"SELFTEST OK LYRA_WRAPUP_OK present={present_n}/24")
    print(message)
    print(json.dumps(metrics, default=str))
    if dry:
        print("DRY RUN — nothing filed")
        return 0
    ok = sc.pulse(SOURCE, message, metrics)
    print("WRAPUP_LANDED" if ok else "WRAPUP_FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
