#!/usr/bin/env python3
"""Minimal post-run verification for a Got Backup heartbeat cycle.

Use AFTER the cycle script has already executed and written leads-found.md.
Checks post-state integrity without re-running the cycle.

Usage:
    python3 scripts/verify_cycle_post.py /path/to/cycleNNN_find_apply.py
"""
import ast, re, sys

def main():
    if len(sys.argv) < 2:
        print("Usage: verify_cycle_post.py <cycle_script.py>")
        sys.exit(1)
    script = sys.argv[1]
    leads = "/home/successbrian/gotbackup-agent-output/leads-found.md"

    with open(script) as f:
        src = f.read()

    # 1. Syntax
    try:
        ast.parse(src)
        print("[OK] ast.parse")
    except SyntaxError as e:
        print(f"[FAIL] syntax: {e}")
        sys.exit(1)

    # 2. Cycle bump: docstring == assignment
    doc_m = re.search(r"cycle\s*#?\s*(\d+)", src, re.I)
    assign_m = re.search(r"CYCLE_NUM\s*=\s*(\d+)", src)
    if not doc_m or not assign_m:
        print("[FAIL] missing cycle docstring or assignment")
        sys.exit(1)
    doc_cycle, assign_cycle = int(doc_m.group(1)), int(assign_m.group(1))
    if doc_cycle != assign_cycle:
        print(f"[FAIL] cycle mismatch: doc={doc_cycle} assign={assign_cycle}")
        sys.exit(1)
    print(f"[OK] cycle={assign_cycle} doc/assign match")

    # 3. No stale previous-cycle literal in the assignment line
    prev = assign_cycle - 1
    assign_line = next((l for l in src.splitlines() if l.strip().startswith("CYCLE_NUM")), "")
    if f"CYCLE_NUM = {prev}" in assign_line or f"CYCLE_NUM  = {prev}" in assign_line:
        print(f"[FAIL] stale CYCLE_NUM={prev} in assignment")
        sys.exit(1)
    print(f"[OK] no stale CYCLE_NUM={prev} in assignment")

    # 4. Header/footer totals match actual row count
    with open(leads) as f:
        content = f.read()
    ROW_RE = re.compile(r"^\|+\s*(\d+)\s*\|\s*\*\*", re.M)
    ids = ROW_RE.findall(content)
    actual_total = len(ids)
    header_m = re.search(r"(\d+)\s+TOTAL LEADS", content)
    if not header_m:
        print("[FAIL] missing header total")
        sys.exit(1)
    h_total = int(header_m.group(1))
    if h_total != actual_total:
        print(f"[FAIL] header total {h_total} != actual {actual_total}")
        sys.exit(1)
    print(f"[OK] header total {h_total} == actual {actual_total}")

    # 5. Unique IDs
    if len(set(ids)) != actual_total:
        dupes = actual_total - len(set(ids))
        print(f"[FAIL] {dupes} duplicate IDs")
        sys.exit(1)
    print(f"[OK] {actual_total} unique IDs")

    print(f"\nPost-run verification PASSED for Cycle #{assign_cycle}")

if __name__ == "__main__":
    main()
