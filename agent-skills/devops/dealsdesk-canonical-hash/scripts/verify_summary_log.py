#!/usr/bin/env python3
"""Verify the last entry in backfill_run_summary.log.

Checks:
1. File ends with a trailing newline (byte 0x0a).
2. Last nonblank line matches the expected caught-up or processing format.
3. Em dash (—) and pipe (|) are present (common pitfall characters).
4. No validation rejection lines ("Refusing to append") in the log.

Usage: python3 verify_summary_log.py [PATH]
Default PATH: /home/successbrian/collab/dealsdesk-canonical-hash/backfill_run_summary.log
"""
import re
import sys
from pathlib import Path

DEFAULT_LOG = Path("/home/successbrian/collab/dealsdesk-canonical-hash/backfill_run_summary.log")

CAUGHT_UP = (
    r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} CDT - Backfill complete\. "
    r"\d+ listings processed\. Exit code 0\. "
    r"System caught up — 0 unindexed of .+ Total\. "
    r"DB verity: 0 unindexed, parsed_at 0\|NULL \(caught-up state, expected\)\.$"
)

PROCESSING = (
    r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} CDT - Backfill complete\. "
    r"\d+ listings processed\. Exit code 0\. "
    r"DB verity: 0 unindexed, parsed_at \d+\|[\d\-:\.T]+.*$"
)


def main() -> int:
    log_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_LOG
    if not log_path.exists():
        print(f"ERROR: {log_path} does not exist")
        return 1

    b = log_path.read_bytes()
    errors = []

    # 1. Trailing newline
    if not b.endswith(b"\n"):
        errors.append(f"FAIL: file does not end with newline (last byte: {b[-1:].hex()})")
    else:
        print("PASS: file ends with newline (0x0a)")

    # 2. Last entry format
    text = b.decode("utf-8")
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines:
        errors.append("FAIL: log file is empty")
        return 1

    last = lines[-1]
    if not (re.match(CAUGHT_UP, last) or re.match(PROCESSING, last)):
        errors.append(f"FAIL: last line does not match expected format: {last!r}")
    else:
        run_type = "caught-up" if re.match(CAUGHT_UP, last) else "processing"
        print(f"PASS: last entry matches {run_type} format")

    # 3. Pitfall characters in last entry
    if "—" not in last:
        errors.append("FAIL: missing em dash (—) in last entry")
    else:
        print("PASS: em dash (—) present")

    if "|" not in last:
        errors.append("FAIL: missing pipe (|) in parsed_at")
    else:
        print("PASS: pipe (|) present in parsed_at")

    # 4. No validation rejection lines
    refusing = [l for l in lines if "Refusing to append" in l]
    if refusing:
        errors.append(f"FAIL: validation rejection lines found: {refusing}")
    else:
        print("PASS: no validation rejection lines in log")

    if errors:
        for e in errors:
            print(e)
        return 1

    print(f"\n=== All verification checks PASSED ({len(lines)} total entries) ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
