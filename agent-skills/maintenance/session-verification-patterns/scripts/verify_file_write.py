#!/usr/bin/env python3
"""verify_file_write.py — Verify a file write succeeded with expected content.

CRITICAL: write_file with mode='append' can silently OVERWRITE the entire
file instead of appending. Always run this after any file write to confirm
expected content is present and prior data was preserved.

Usage:
    python3 scripts/verify_file_write.py <filepath> <expected_substring>
    python3 scripts/verify_file_write.py <filepath> <expected_substring> <min_lines>

Exit 0 if all checks pass, 1 otherwise.
"""
import sys
import os

def main():
    if len(sys.argv) < 3:
        print("Usage: verify_file_write.py <filepath> <expected_substring> [min_lines]")
        sys.exit(2)

    filepath = sys.argv[1]
    expected = sys.argv[2]
    min_lines = int(sys.argv[3]) if len(sys.argv) > 3 else 1

    checks = []

    # Check 1: File exists
    exists = os.path.isfile(filepath)
    checks.append(("File exists", exists, filepath))

    if not exists:
        for name, ok, detail in checks:
            print(f"{'OK' if ok else 'FAIL'} {name} {detail}")
        print(f"\n=== VERIFICATION: 0/{len(checks)} PASSED ===")
        sys.exit(1)

    # Check 2: Read content and verify expected substring present
    with open(filepath) as f:
        content = f.read()
    found = expected in content
    checks.append(("Expected content present", found, f"looking for: {expected!r}"))

    # Check 3: File has at least N lines (prior data preserved)
    line_count = len(content.strip().split('\n'))
    enough_lines = line_count >= min_lines
    checks.append(("Sufficient lines", enough_lines, f"lines={line_count}, min={min_lines}"))

    # Report
    for name, ok, detail in checks:
        print(f"{'OK' if ok else 'FAIL'} {name} {detail}")

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    print(f"\n=== VERIFICATION: {passed}/{total} PASSED ===")
    sys.exit(0 if passed == total else 1)
