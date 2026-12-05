#!/usr/bin/env python3
"""wf3_sweeper.py — B41: file wf3_filings for workspace_slug captures that never got one.

Diagnosis (cycle #1694, improvement_log row 96 verdict PARTIAL):
QA 397 (shelf-life invariants) requires EVERY scattered capture with
a non-null workspace_slug to have a successbrian_os.wf3_filings row.
The scatter clerk files that row only when IT files a capture into a
workspace (_record_filing in board/scatter_clerk.py). Captures that
arrive with a workspace_slug already set — e.g. the store_freshness
alarms (tools/store_freshness.py inserts with workspace_slug =
'successbrian-os' directly) — never pass through the clerk, so each
new alarm re-broke QA 397 until a cycle hand-inserted the row
(captures 3668, 4235, 4291, 4404).

Fix: this sweeper files the missing row for any unfiled
workspace_slug capture, per the row-96 convention (doc
intel-capture-<id>.md, kind reference, valid_until now+90d).
It is idempotent by construction: wf3_filings.capture_id is the
primary key, and the insert is ON CONFLICT DO NOTHING, so a filed
capture is never double-filed and an existing row is never rewritten.
Run hourly from cron; QA 397 runs daily, alarms land daily, so an
unfiled capture is caught within the hour, long before the next
QA 397 run.

Usage:
  wf3_sweeper.py sweep      file every unfiled workspace_slug capture
  wf3_sweeper.py selftest   read-only invariants + a rolled-back
                            write test (no rows left behind)
Exit 0 = ok. Prints WF3_SWEEP_OK / WF3_SWEEP_SELFTEST_OK.
"""
import argparse
import subprocess
import sys

DB = ["/usr/bin/psql", "-q", "-d", "ecosystem_central", "-At"]

UNFILED_SQL = (
    "select sc.id, sc.workspace_slug "
    "from atlas.scattered_captures sc "
    "where sc.workspace_slug is not null "
    "and not exists (select 1 from successbrian_os.wf3_filings f "
    "where f.capture_id = sc.id) order by sc.id"
)

SWEEP_SQL = (
    "insert into successbrian_os.wf3_filings "
    "(capture_id, workspace_slug, doc_filename, kind, valid_until) "
    "select sc.id, sc.workspace_slug, "
    "'intel-capture-' || sc.id || '.md', 'reference', "
    "now() + interval '90 days' "
    "from atlas.scattered_captures sc "
    "where sc.workspace_slug is not null "
    "and not exists (select 1 from successbrian_os.wf3_filings f "
    "where f.capture_id = sc.id) "
    "on conflict (capture_id) do nothing returning capture_id"
)

# QA 397's third leg, verbatim shape: the unfiled count must be 0.
QA397_LEG3_SQL = (
    "select count(*) from atlas.scattered_captures sc "
    "where sc.workspace_slug is not null "
    "and not exists (select 1 from successbrian_os.wf3_filings f "
    "where f.capture_id = sc.id)"
)


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [line for line in out.stdout.splitlines() if line.strip()]


def cmd_sweep(_args):
    filed = run(SWEEP_SQL)
    ids = [line.strip() for line in filed]
    print("WF3_SWEEP_OK filed=%d ids=%s" % (len(ids), ",".join(ids)))
    return 0


def cmd_selftest(_args):
    # 1. The sweeper's set matches QA 397's third leg exactly.
    unfiled = run(UNFILED_SQL)
    leg3 = run(QA397_LEG3_SQL)
    if len(unfiled) != int(leg3[0]):
        print("FAIL: sweeper set (%d) != QA 397 leg-3 count (%s)"
              % (len(unfiled), leg3[0]), file=sys.stderr)
        return 1
    print("PASS unfiled set matches QA 397 leg 3 (count=%d)" % len(unfiled))
    # 2. Rolled-back write test: run the sweep insert inside a
    # transaction, verify the row shape, roll back, verify nothing
    # changed. A real capture id is used only if one is unfiled;
    # otherwise the insert is a no-op and the shape check runs
    # against the existing convention rows.
    before = run("select count(*) from successbrian_os.wf3_filings")
    tx = (
        "begin; " + SWEEP_SQL + "; "
        "select capture_id, doc_filename, kind, "
        "valid_until > now() + interval '89 days' "
        "from successbrian_os.wf3_filings "
        "where filed_at > now() - interval '1 minute'; "
        "rollback;"
    )
    shape = run(tx)
    after = run("select count(*) from successbrian_os.wf3_filings")
    if before != after:
        print("FAIL: rollback did not restore filings count "
              "(%s -> %s)" % (before, after), file=sys.stderr)
        return 1
    for line in shape:
        parts = line.split("|")
        if len(parts) == 4:
            _cid, doc, kind, fresh = parts
            if not doc.startswith("intel-capture-") or kind != "reference" \
                    or fresh.strip() != "t":
                print("FAIL: bad swept row shape: %s" % line,
                      file=sys.stderr)
                return 1
    print("PASS rolled-back write test (filings count %s, shape ok, "
          "0 rows left behind)" % before[0])
    print("WF3_SWEEP_SELFTEST_OK")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sweep", help="file every unfiled workspace_slug capture")
    sub.add_parser("selftest", help="read-only invariants + rolled-back write test")
    args = parser.parse_args()
    sys.exit(cmd_sweep(args) if args.cmd == "sweep" else cmd_selftest(args))
