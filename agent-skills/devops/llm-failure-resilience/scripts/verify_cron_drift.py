#!/usr/bin/env python3
"""Verify cron drift after LLM failure auto-fixer runs.

Scans ~/.hermes/profiles/altair/cron/jobs.json for:
- Unpinned jobs (model=None, provider=None) with stale deepseek/minimax snapshots
- Specific target jobs that should be pinned

Exit 0 if clean, exit 1 if drift found.
"""
import json
import sys
from pathlib import Path

JOBS_PATH = Path("/home/successbrian/.hermes/profiles/altair/cron/jobs.json")

def main():
    with open(JOBS_PATH) as f:
        data = json.load(f)

    jobs = data.get("jobs", [])
    issues = []
    fixed = []

    for job in jobs:
        name = job.get("name", "")
        model = job.get("model")
        provider = job.get("provider")
        p_snap = job.get("provider_snapshot")
        m_snap = job.get("model_snapshot")

        # Target job we expect to be pinned
        if name == "Company Target Fit Enrichment":
            if model == "kilo-auto/free" and provider == "kilocode" and p_snap is None and m_snap is None:
                fixed.append(f"OK: {name} pinned to kilocode/kilo-auto/free, snapshots cleared")
            else:
                issues.append(f"DRIFT: {name} model={model} provider={provider} p_snap={p_snap} m_snap={m_snap}")
            continue

        # Generic drift pattern
        if (model is None and provider is None) and (
            p_snap in ("deepseek", "minimax") or ("deepseek" in str(m_snap or ""))
        ):
            issues.append(f"DRIFT: {name} model={model} provider={provider} p_snap={p_snap} m_snap={m_snap}")

    print("VERIFICATION SNAPSHOT")
    print(f"  Scanned jobs: {len(jobs)}")

    if issues:
        print("RESULT: FAILED")
        for i in issues:
            print(f"  - {i}")
        sys.exit(1)
    else:
        print("RESULT: PASSED")
        for f in fixed:
            print(f"  - {f}")
        sys.exit(0)

if __name__ == "__main__":
    main()
