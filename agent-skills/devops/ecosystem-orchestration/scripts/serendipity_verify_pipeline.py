#!/usr/bin/env python3
"""
Serendipity Pipeline End-to-End Verification Script.

Tests the full pipeline: capture → scheduler → dig rounds → integration.
Run this when onboarding a new environment or troubleshooting a suspected break.

Usage:
    python3 scripts/serendipity_verify_pipeline.py [--cleanup]
    # --cleanup: removes the test capture/dig after verification (default: keep)

Prerequisites:
    - serendipity_capture.py, serendipity_scheduler.py, ecosystem_integration.py
      must exist in /home/successbrian/scripts/
    - PostgreSQL access to ecosystem_central as successbrian
    - Cron entries for scheduler (0 * * * *) and integration (30 * * * *) should be installed
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime

SCRIPTS_DIR = "/home/successbrian/scripts"
DB = "ecosystem_central"
TEST_RESEARCH_ID = f"e2e_test:verify_{int(time.time())}"
cleanup = "--cleanup" in sys.argv

PASS = "✅"
FAIL = "❌"
SKIP = "⏭️"

results = []

def check(name, condition, detail=""):
    status = PASS if condition else FAIL
    results.append((name, condition, detail))
    print(f"  {status} {name}" + (f" — {detail}" if detail else ""))


def psql(sql, timeout=15):
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", DB, "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=timeout
    )
    if r.returncode != 0:
        raise RuntimeError(f"psql failed: {r.stderr.strip()[:200]}")
    return r.stdout.strip()


def run(cmd, timeout=300, cwd=SCRIPTS_DIR):
    r = subprocess.run(
        ["python3"] + cmd,
        capture_output=True, text=True, timeout=timeout,
        cwd=cwd,
    )
    return r


def main():
    print(f"=== Serendipity Pipeline Verification — {datetime.now().isoformat()} ===\n")

    # --- Stage 0: Prerequisities ---
    print("[Stage 0] Prerequisites")

    scripts_to_check = [
        "serendipity_capture.py",
        "serendipity_scheduler.py",
        "mini_deep_dig_runner.py",
        "multi_source_intel.py",
        "ecosystem_integration.py",
        "serendipity_extractor.py",
    ]
    for s in scripts_to_check:
        exists = os.path.exists(f"{SCRIPTS_DIR}/{s}")
        check(f"Script exists: {s}", exists)

    # --- Stage 1: Create test capture ---
    print("\n[Stage 1] Create test capture")
    sys.path.insert(0, SCRIPTS_DIR)
    from serendipity_capture import capture_side_finding, setup_tables, get_pending_captures

    setup_tables()
    cid = capture_side_finding(
        source_research_id=TEST_RESEARCH_ID,
        source_entity_type="test",
        source_entity_id=f"verify:{int(time.time())}",
        side_finding_title="Test: Lithium brine deposit near Bakersfield, CA - resource estimate",
        side_finding_summary="E2E verification test capture for lithium clay deposit in Kern County.",
        source_url="https://www.conservation.ca.gov/brd/Pages/default.aspx",
        source_snippet="California Department of Conservation - lithium brine extraction permits",
        capture_context={"original_query": "lithium brine Bakersfield CA", "agent": "verify_script"},
        priority=8
    )
    check(f"Capture created (ID={cid})", cid > 0, f"priority=8")

    # --- Stage 2: Run scheduler ---
    print("\n[Stage 2] Run scheduler")
    r = run(["serendipity_scheduler.py"], timeout=300)
    check(f"Scheduler exit 0", r.returncode == 0,
          f"mode={r.stdout.split('MODE=')[1].split('\n')[0].strip()}" if "MODE=" in r.stdout else "")
    check("Scheduler created a dig", "Created dig" in r.stdout, r.stdout[-200:] if "Created dig" in r.stdout else "")
    check("All rounds completed", r.stdout.count("Round") > 0 and "finalized" in r.stdout,
          f"{r.stdout.count('Round')} rounds, finalized={'yes' if 'finalized' in r.stdout else 'no'}")

    # Extract dig_id from scheduler output
    dig_id = None
    for line in r.stdout.split('\n'):
        if "Created dig #" in line:
            try:
                dig_id = int(line.split("Created dig #")[1].split(" ")[0])
            except (ValueError, IndexError):
                pass
    check(f"Dig ID extracted ({dig_id})", dig_id is not None)

    # --- Stage 3: Verify dig in DB ---
    print("\n[Stage 3] Verify dig in database")
    if dig_id:
        # Check dig status
        row = psql(f"SELECT status, revenue_potential, rounds_completed, dig_mode FROM altair.mini_deep_digs WHERE id={dig_id};")
        if row:
            parts = row.split('|')
            check(f"Dig #{dig_id} completed", parts[0] == 'completed',
                  f"revenue={parts[1]}, rounds={parts[2]}/{parts[2] if len(parts)>2 else '?'}, mode={parts[3] if len(parts)>3 else '?'}")
        else:
            check(f"Dig #{dig_id} found in DB", False, "not found")

        # Check rounds
        round_count = psql(f"SELECT COUNT(*) FROM altair.mini_deep_dig_rounds WHERE dig_id={dig_id};")
        check(f"Rounds stored ({round_count})", int(round_count) > 0)

        # Check capture status
        cap_row = psql(f"SELECT status FROM altair.serendipity_captures WHERE id={cid};")
        check(f"Capture #{cid} completed", cap_row == 'completed', f"status={cap_row}")

    # --- Stage 4: Run integration ---
    print("\n[Stage 4] Run integration processor")
    r = run(["ecosystem_integration.py", "process"], timeout=120)
    check("Integration exit 0", r.returncode == 0)
    check("Integration found digs", "Found" in r.stdout and "completed digs to process" in r.stdout,
          r.stdout.split("Found")[1].split("completed digs")[0].strip() if "Found" in r.stdout else "")

    if dig_id:
        # Check pipeline tasks created
        task_count = psql(f"""SELECT COUNT(*) FROM public.tasks
                              WHERE description::text LIKE '%\"dig_id\": {dig_id}%';""")
        check(f"Pipeline tasks created ({task_count})", int(task_count) > 0)

        # Check knowledge_bridge broadcast
        bridge_count = psql(f"""SELECT COUNT(*) FROM altair.knowledge_bridge
                               WHERE body::text LIKE '%\"dig_id\": {dig_id}%';""")
        check(f"Knowledge bridge broadcast ({bridge_count})", int(bridge_count) > 0)

    # --- Stage 5: Check cron entries ---
    print("\n[Stage 5] Verify cron entries")
    r = subprocess.run(["crontab", "-u", "successbrian", "-l"], capture_output=True, text=True, timeout=10)
    cron_out = r.stdout if r.returncode == 0 else ""
    check("Scheduler cron entry exists", "serendipity_scheduler.py" in cron_out,
          "0 * * * *" if "serendipity_scheduler.py" in cron_out else "")
    check("Integration cron entry exists", "ecosystem_integration.py" in cron_out)

    # --- Summary ---
    print("\n" + "=" * 60)
    passed = sum(1 for _, c, _ in results if c)
    failed = sum(1 for _, c, _ in results if not c)
    print(f"Results: {passed} passed, {failed} failed out of {len(results)} checks")

    if failure_checks := [n for n, c, _ in results if not c]:
        print(f"Failed: {failure_checks}")

    # --- Cleanup ---
    if cleanup and dig_id:
        print(f"\n[Cleanup] Removing test capture #{cid} and dig #{dig_id}...")
        psql(f"DELETE FROM altair.mini_deep_dig_rounds WHERE dig_id={dig_id};")
        psql(f"DELETE FROM altair.mini_deep_digs WHERE id={dig_id};")
        psql(f"DELETE FROM altair.serendipity_captures WHERE id={cid};")
        print("  ✅ Test data removed")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
