#!/usr/bin/env python3
"""Audit all cron jobs for relative script paths that may resolve incorrectly.

Scan every profile's cron/jobs.json for relative `script` values.
Relative paths are vulnerable to the gateway resolving them against
/home/agents/workspace/ instead of the job's configured workdir.

Usage: python3 scripts/verify-cron-paths.py
"""
import json
import os

PROFILES = ["/home/successbrian/.hermes/profiles"]

def main():
    all_paths = []
    for base in PROFILES:
        if os.path.isdir(base):
            for root, dirs, files in os.walk(base):
                if "jobs.json" in files and "cron" in root:
                    all_paths.append(os.path.join(root, "jobs.json"))

    total_jobs = 0
    relative_jobs = []
    absolute_jobs = 0

    for jpath in all_paths:
        try:
            with open(jpath) as f:
                data = json.load(f)
        except (json.JSONDecodeError, PermissionError) as e:
            print(f"WARN: Cannot read {jpath}: {e}")
            continue

        jobs = data.get("jobs", []) if isinstance(data, dict) else data if isinstance(data, list) else []

        for j in jobs:
            total_jobs += 1
            script = j.get("script", "")
            if script and not script.startswith("/") and not script.startswith("./"):
                name = j.get("name", "unknown")
                jid = j.get("id", "?")
                workdir = j.get("workdir", "null")
                relative_jobs.append((name, jid, script, workdir))
            elif script:
                absolute_jobs += 1

    print(f"Total cron jobs scanned: {total_jobs}")
    print(f"Absolute paths: {absolute_jobs}")
    print(f"Relative paths (at risk): {len(relative_jobs)}")
    print()

    if relative_jobs:
        print("Jobs with relative script paths:")
        print("-" * 80)
        for name, jid, script, workdir in relative_jobs[:30]:
            print(f"  {name} ({jid[:8]})")
            print(f"    script={script}  workdir={workdir}")
        if len(relative_jobs) > 30:
            print(f"  ... and {len(relative_jobs) - 30} more")
        print()
        print("RECOMMENDATION: Convert these to absolute paths in jobs.json.")
        print("See references/cron-path-resolution-bug.md for the full incident.")
        return 1
    else:
        print("All cron jobs use absolute paths. No action needed.")
        return 0

if __name__ == "__main__":
    raise SystemExit(main())