#!/usr/bin/env python3
"""Triaged-rule probe (Spencer cycle #1871 fix persistence check).

Regression tripwire for the decision_queue --rule defect fixed in
cycle #1871: _write_back only applied a capture ruling when
status='raw', but the queue's unruled leg is depth='brian_decision'
AND ruled_at IS NULL, and the clerk triages captures to 'triaged'
at filing - so a triaged-but-unruled capture (e.g. #4756, the B42
blocker) could never be ruled. The fix gates the update on
ruled_at IS NULL.

Probe: reset the labeled B8 disposable capture to triaged +
ruled_at NULL + depth brian_decision, sync, rule it with a test
ruling, and verify both sides (capture ruled_at set + ruling_why
carries the test ruling; queue row ruled). Leaves the disposable
row ruled with a test ruling, exactly like the tool's own
--selftest does; the selftest resets it to raw on its next run.
Exit 0 + RULE_TRIAGED_OK on pass, else 1 with the detail.
"""
import subprocess
import sys

RULING = "selftest ruling: triaged rule probe"
TITLE = "B8 selftest disposable"


def psql(sql):
    r = subprocess.run(["psql", "ecosystem_central", "-At", "-c", sql],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print("PSQL_ERROR: %s" % r.stderr.strip()[:200])
        sys.exit(1)
    return r.stdout.strip()


def run(args):
    return subprocess.run(["python3", "tools/decision_queue.py"] + args,
                          capture_output=True, text=True, timeout=120)


def main() -> int:
    cap_id = psql("select id from atlas.scattered_captures "
                  "where title = '%s' order by id limit 1" % TITLE)
    if not cap_id:
        cap_id = psql("insert into atlas.scattered_captures "
                      "(context, depth, raw_text, status, title) values "
                      "('B8 selftest disposable', 'brian_decision', "
                      "'B8 selftest disposable', 'raw', "
                      "'B8 selftest disposable') returning id")
        if not cap_id:
            print("PROBE_SETUP_FAIL: could not find or create disposable capture")
            return 1
    psql("update atlas.scattered_captures set status = 'triaged', "
         "ruled_at = null, ruling_why = null, triaged_at = now(), "
         "depth = 'brian_decision' where id = %s" % cap_id)
    # Sync never touches a ruled queue row, so drop the probe's old
    # ruled row first (same pattern as the B8b-2 selftest probe);
    # --sync then re-adds it as pending for a real rule attempt.
    psql("delete from successbrian_os.decision_queue "
         "where source_ref = 'capture:%s'" % cap_id)
    r = run(["--sync"])
    if r.returncode != 0:
        print("PROBE_SYNC_FAIL: %s" % (r.stderr or r.stdout).strip()[:200])
        return 1
    r = run(["--rule", "capture:%s" % cap_id, "--ruling", RULING,
             "--by", "selftest"])
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "[applied]" not in out:
        print("PROBE_RULE_FAIL rc=%d: %s" % (r.returncode, out.strip()[:300]))
        return 1
    ruled = psql("select ruled_at is not null and ruling_why = '%s' "
                 "from atlas.scattered_captures where id = %s" % (RULING, cap_id))
    qrow = psql("select status from successbrian_os.decision_queue "
                "where source_ref = 'capture:%s'" % cap_id)
    if ruled != "t" or qrow != "ruled":
        print("PROBE_VERIFY_FAIL: capture_ruled=%s queue=%s" % (ruled, qrow))
        return 1
    # Clean up the probe's own queue row (same hygiene as the tool's
    # --selftest cleanup): a leftover 'ruled' row on the UNIQUE
    # source_ref would block the next sync from re-adding this
    # disposable capture as pending. The capture itself stays ruled
    # with the test ruling, like the selftest leaves it.
    psql("delete from successbrian_os.decision_queue "
         "where source_ref = 'capture:%s'" % cap_id)
    print("RULE_TRIAGED_OK capture=%s" % cap_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
