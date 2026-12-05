#!/usr/bin/env python3
"""
Ad-hoc verification for collect_cycleNNN.py scripts
Tests the key behaviors for a Got Backup heartbeat cycle:
  1. Dual-file dedup (leads-found.md + .backup_leads_cycle656_pre.md)
  2. MAX_PER_SOURCE=2 cap enforced
  3. Dry-run does NOT write to leads file
  4. Output JSON is valid and contains expected keys
  5. Header line is updated correctly after live run
  6. No duplicate names within cycle output
  7. Source/profession coherence
"""
import subprocess
import sys
import os
import json
import hashlib
import re

LEADS_FILE = "/home/successbrian/gotbackup-agent-output/leads-found.md"
BACKUP_FILE = "/home/successbrian/gotbackup-agent-output/.backup_leads_cycle656_pre.md"
# Change OUTPUT_JSON and SCRIPT to match the cycle being verified
OUTPUT_JSON = "/home/successbrian/gotbackup-agent-output/cycle706_output.json"
SCRIPT = "/home/successbrian/gotbackup-agent-output/collect_cycle706.py"

PASS = 0
FAIL = 0


def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}  {detail}")


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main(cycle=None, expected_total=None, expected_deployed=10):
    global PASS, FAIL
    if cycle and expected_total:
        # Override paths for other cycles
        output_json = f"/home/successbrian/gotbackup-agent-output/cycle{cycle}_output.json"
        script = f"/home/successbrian/gotbackup-agent-output/collect_cycle{cycle}.py"
    else:
        output_json = OUTPUT_JSON
        script = SCRIPT
        expected_total = 114
        cycle = 706

    print("=" * 70)
    print(f"VERIFICATION: collect_cycle{cycle}.py")
    print("=" * 70)

    print("\n[1] Prerequisite files exist")
    check("leads-found.md exists", os.path.exists(LEADS_FILE))
    check("backup file exists", os.path.exists(BACKUP_FILE))
    check("script exists", os.path.exists(script))
    check("output JSON exists", os.path.exists(output_json))

    print("\n[2] Dry-run is idempotent (no file writes)")
    pre_hash = file_sha256(LEADS_FILE)
    result = subprocess.run(
        ["python3", script, "--dry-run"],
        capture_output=True, text=True, timeout=120,
        cwd="/home/successbrian/gotbackup-agent-output"
    )
    post_hash = file_sha256(LEADS_FILE)
    check("dry-run exit code 0", result.returncode == 0, f"got {result.returncode}")
    check("leads file unchanged after dry-run", pre_hash == post_hash)
    check("dry-run output mentions DRY RUN", "DRY RUN" in result.stdout)

    print("\n[3] Output JSON is valid + schema check")
    with open(output_json) as f:
        data = json.load(f)
    check("JSON is parseable", True)
    check("has 'cycle' key", "cycle" in data)
    check("has 'leads_added' key", "leads_added" in data)
    check("has 'total_leads' key", "total_leads" in data)
    check("has 'leads' array", isinstance(data.get("leads"), list))
    check(f"leads_added == {expected_deployed}", data.get("leads_added") == expected_deployed,
          f"got {data.get('leads_added')}")
    check(f"leads array has {expected_deployed} items", len(data.get("leads", [])) == expected_deployed)
    check(f"total_leads == {expected_total}", data.get("total_leads") == expected_total,
          f"got {data.get('total_leads')}")

    print("\n[4] Each lead has required fields")
    required = {"id", "name", "profession", "location", "fit", "source"}
    for i, lead in enumerate(data.get("leads", [])):
        missing = required - set(lead.keys())
        check(f"lead[{i}] has all 6 fields", not missing, f"missing: {missing}")
        check(f"lead[{i}] name is non-empty", bool(lead.get("name")))
        check(f"lead[{i}] source contains 'people_unified'",
              "people_unified" in lead.get("source", ""))

    print("\n[5] No duplicates within cycle output")
    names = [l["name"] for l in data.get("leads", [])]
    check(f"all {expected_deployed} names are unique", len(names) == len(set(names)),
          f"duplicates: {[n for n in names if names.count(n) > 1]}")

    print("\n[6] Dual-file dedup verification")
    cycle_names_upper = {n.upper() for n in names}
    backup_names = set()
    try:
        with open(BACKUP_FILE) as f:
            for line in f:
                for m in re.finditer(r'\*\*([^*]+?)\*\*', line):
                    nm = m.group(1).strip().upper()
                    if nm and not nm.replace(" ", "").isdigit() and nm not in ("TOTAL", "LEADS", "NEW"):
                        backup_names.add(nm)
    except FileNotFoundError:
        pass
    overlap = cycle_names_upper & backup_names
    check("no overlap between new leads and backup file",
          len(overlap) == 0, f"overlap: {overlap}")

    print("\n[7] MAX_PER_SOURCE cap enforced (2 per source)")
    src_counts = {}
    for lead in data.get("leads", []):
        src = lead["source"].split("/ ", 1)[-1].strip()
        src_counts[src] = src_counts.get(src, 0) + 1
    all_under_cap = all(c <= 2 for c in src_counts.values())
    check("no source contributes > 2 leads", all_under_cap, f"counts: {src_counts}")
    print(f"      source distribution: {src_counts}")

    print("\n[8] leads-found.md header is current")
    with open(LEADS_FILE) as f:
        header = f.read(500)
    check(f"header mentions Cycle #{cycle}", f"Cycle #{cycle}" in header)
    check(f"header says {expected_total} TOTAL", f"{expected_total} TOTAL" in header)
    check(f"header says {expected_deployed} DEPLOYED", f"{expected_deployed} DEPLOYED" in header)

    print("\n[9] Source/occupation coherence")
    source_profs = {}
    for lead in data.get("leads", []):
        src = lead["source"].split("/ ", 1)[-1].strip()
        prof = lead["profession"].lower()
        source_profs.setdefault(src, set()).add(prof)
    print(f"      profs per source: { {k: sorted(v) for k, v in source_profs.items()} }")
    nurse_srcs = {"npi_chicago_aurora", "npi_chicago_joliet", "npi_visalia", "npi_chicago_elgin"}
    for src in nurse_srcs & source_profs.keys():
        check(f"{src} has nurse professions", any("nurse" in p for p in source_profs[src]))
    church_profs = source_profs.get("church-directory", set())
    check("church-directory has pastoral prof", any("pastor" in p for p in church_profs))
    teacher_srcs = {"bloomington_khs_teacher"}
    for src in teacher_srcs & source_profs.keys():
        check(f"{src} has teacher prof", any("teacher" in p for p in source_profs[src]))

    print("\n" + "=" * 70)
    print(f"RESULT: {PASS} passed, {FAIL} failed")
    print("=" * 70)
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    # Usage: python3 verify-collect-cycle.py [cycle_num] [expected_total]
    if len(sys.argv) >= 2:
        c = int(sys.argv[1])
        total = int(sys.argv[2]) if len(sys.argv) >= 3 else 114
        main(cycle=c, expected_total=total)
    else:
        main()
