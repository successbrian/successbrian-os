#!/usr/bin/env python3
"""Reusable ad-hoc verification for Got Backup heartbeat cycle scripts.

Usage:
    python3 scripts/verify_cycle.py /path/to/cycleNNN_find_apply.py

Checks:
    1. Source-level cycle-number consistency
    2. Clean execution with expected candidate count
    3. leads-found.md header/total alignment
    4. existing_ids.txt sync (may be superset of file IDs due to union approach)
    5. New lead IDs present in output file
    6. Verification PASSED line in output
"""
import subprocess, re, sys, os

def check(name, cond, detail=""):
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    return cond

def main():
    if len(sys.argv) < 2:
        print("Usage: verify_cycle.py <cycle_script.py>")
        sys.exit(1)
    script = sys.argv[1]
    cycle_dir = os.path.dirname(os.path.abspath(script)) or "."
    leads = os.path.join(cycle_dir, "leads-found.md")
    ids_file = os.path.join(cycle_dir, "existing_ids.txt")

    src = open(script).read()
    # Cycle number: match both "Cycle #1166" and "Cycle 1166" in docstring
    cycle_match = re.search(r"[Cc]ycle\s*#?\s*(\d+)", src)
    cycle_num = cycle_match.group(1) if cycle_match else None

    ok = True
    ok &= check("docstring cycle present", cycle_num is not None, f"cycle={cycle_num}")
    ok &= check("CYCLE_NUM var present", f"CYCLE_NUM = {cycle_num}" in src or f"CYCLE_NUM  = {cycle_num}" in src)
    if cycle_num:
        ok &= check(f"no stale cycle={int(cycle_num)-1}", f"CYCLE_NUM = {int(cycle_num)-1}" not in src and f"CYCLE_NUM  = {int(cycle_num)-1}" not in src)

    # Run the script
    r = subprocess.run([sys.executable, script], capture_output=True, text=True, timeout=300)
    ok &= check("script exit 0", r.returncode == 0, f"exit={r.returncode}")

    # Check output for verification pass
    combined_output = r.stdout + r.stderr
    verify_pass = "Verification PASSED" in combined_output or "✓ Verification PASSED" in combined_output
    ok &= check("verification passed", verify_pass)

    # Check for new leads found
    new_leads_m = re.search(r"Total verified new prospects:\s*(\d+)", combined_output)
    new_count = int(new_leads_m.group(1)) if new_leads_m else 0
    ok &= check("new prospects found", new_count > 0, f"found {new_count}")

    # Leads file checks
    if os.path.exists(leads):
        lf = open(leads).read()
        header_m = re.search(r"Got Backup Heartbeat Cycle #(\d+)", lf)
        ok &= check("header cycle matches", header_m and header_m.group(1) == cycle_num,
                     f"header={header_m.group(1) if header_m else 'missing'}")
        total_m = re.search(r"(\d+) TOTAL LEADS", lf)
        if total_m:
            total = int(total_m.group(1))
            ok &= check("total count present", total > 0, f"total={total}")
            # Count actual lead rows in file
            actual_rows = len(re.findall(r"^|\|+\s*\d+\s*\|\s*\*\*", lf, re.MULTILINE))
            ok &= check("total count matches rows", actual_rows == total,
                         f"rows={actual_rows}, header={total}")

            if os.path.exists(ids_file):
                ids = [int(x.strip()) for x in open(ids_file) if x.strip().isdigit()]
                # existing_ids.txt may be a superset (legacy IDs cleaned from file but not tracking)
                file_ids = set(int(x) for x in re.findall(r"\|\s*(\d{6,})\s*\|", lf))
                ok &= check("ID registry contains all file IDs", file_ids.issubset(set(ids)),
                             f"file_ids={len(file_ids)}, tracking_ids={len(ids)}")
                # Verify new lead IDs from stdout JSON are in the file
                stdout_json = os.path.join(cycle_dir, f"cycle{cycle_num}_stdout.json")
                if os.path.exists(stdout_json):
                    import json
                    sj = json.load(open(stdout_json))
                    new_ids = sj.get('new_lead_ids', [])
                    missing = [i for i in new_ids if i not in file_ids]
                    ok &= check("new lead IDs in file", len(missing) == 0,
                                 f"missing={len(missing)}: {missing[:3]}")

