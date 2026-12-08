#!/usr/bin/env python3
"""Ruling-audit capture-state tripwire (B44 piece 4a, Spencer cycle #1870).

Asserts /tmp/ruling-audit/capture_state.json filed set == the set of
flag ids with live 'Ruling-audit flag:%' Intel Bridge captures.
The Nov 15 baseline state file was lost when /tmp cleared; this check
fails if the state goes missing or drifts again, so a re-run of the
report step cannot mass-file duplicate captures. Restore source for
a missing state file: ~/ruling-audit-state/capture_state.json.
Exit 0 + RULING_AUDIT_STATE_OK on match, else 1 with the diff.
"""
import json
import subprocess
import sys
from pathlib import Path

STATE = Path("/tmp/ruling-audit/capture_state.json")
SQL = ("select distinct substring(raw_text from "
       "'RULING-AUDIT FLAG \\[([^\\]]+)\\]') from atlas.scattered_captures "
       "where title like 'Ruling-audit flag:%'")


def main() -> int:
    if not STATE.exists():
        print("RULING_AUDIT_STATE_MISSING: no state file at %s" % STATE)
        return 1
    try:
        filed = set(json.loads(STATE.read_text())["filed"])
    except (ValueError, KeyError) as e:
        print("RULING_AUDIT_STATE_UNREADABLE: %s" % e)
        return 1
    r = subprocess.run(["psql", "ecosystem_central", "-At", "-c", SQL],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print("RULING_AUDIT_STATE_DB_ERROR: %s" % r.stderr.strip()[:200])
        return 1
    live = {l.strip() for l in r.stdout.splitlines() if l.strip()}
    missing = sorted(live - filed)
    extra = sorted(filed - live)
    print("filed=%d live=%d missing=%d extra=%d"
          % (len(filed), len(live), len(missing), len(extra)))
    if missing:
        print("MISSING (live capture, not in state): %s" % missing[:10])
    if extra:
        print("EXTRA (in state, no live capture): %s" % extra[:10])
    if missing or extra:
        return 1
    print("RULING_AUDIT_STATE_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
