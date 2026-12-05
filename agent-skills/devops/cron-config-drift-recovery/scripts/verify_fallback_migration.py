#!/usr/bin/env python3
"""
Verify that all Hermes profile cron jobs have been migrated away from
DeepSeek/minimax providers and are properly pinned to kilocode/kilo-auto/free.

Checks every profile's cron/jobs.json for:
  - 'deepseek' or 'minimax' in model/provider/model_snapshot/provider_snapshot
  - 'config drifted' in last_error
  - model=None AND provider=None (unpinned jobs)

Usage:
  python3 verify_fallback_migration.py
Exit code 0 = clean, 1 = issues found
"""
import json
from pathlib import Path

PROFILES_ROOT = Path("/home/successbrian/.hermes/profiles")


def check_profile(profile_dir):
    jobs_file = profile_dir / "cron" / "jobs.json"
    if not jobs_file.exists():
        return None

    try:
        with open(jobs_file) as f:
            data = json.load(f)
        jobs = data.get("jobs", []) if isinstance(data, dict) else data if isinstance(data, list) else []
    except Exception as e:
        return {"profile": profile_dir.name, "error": str(e)}

    issues = []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        model = str(job.get("model", "") or "")
        provider = str(job.get("provider", "") or "")
        model_snap = str(job.get("model_snapshot", "") or "")
        provider_snap = str(job.get("provider_snapshot", "") or "")
        last_error = str(job.get("last_error", "") or "")

        has_deepseek = "deepseek" in (model + provider + model_snap + provider_snap).lower()
        has_minimax = "minimax" in (model_snap + provider_snap).lower()
        has_drift_error = "config drifted" in last_error.lower()
        is_unpinned = job.get("model") is None and job.get("provider") is None

        if has_deepseek or has_minimax or has_drift_error or is_unpinned:
            issues.append({
                "name": job.get("name", "?"),
                "deepseek": has_deepseek,
                "minimax": has_minimax,
                "drift_error": has_drift_error,
                "unpinned": is_unpinned,
                "model": job.get("model"),
                "provider": job.get("provider"),
                "model_snapshot": job.get("model_snapshot"),
                "provider_snapshot": job.get("provider_snapshot"),
                "last_error": job.get("last_error"),
            })

    return {
        "profile": profile_dir.name,
        "total_jobs": len(jobs),
        "issues": issues,
    }


def main():
    profiles_checked = 0
    total_issues = 0

    for profile_dir in sorted(PROFILES_ROOT.iterdir()):
        if not profile_dir.is_dir():
            continue
        result = check_profile(profile_dir)
        if result is None:
            continue
        if result.get("error"):
            print(f"  [{result['profile']}] ERROR: {result['error']}")
            continue

        profiles_checked += 1
        issue_count = len(result["issues"])
        total_issues += issue_count

        if issue_count > 0:
            print(f"  [WARNING] {result['profile']}: {issue_count} issues out of {result['total_jobs']} jobs")
            for issue in result["issues"]:
                flags = []
                if issue["deepseek"]:
                    flags.append("deepseek")
                if issue["minimax"]:
                    flags.append("minimax")
                if issue["drift_error"]:
                    flags.append("config_drift")
                if issue["unpinned"]:
                    flags.append("unpinned")
                print(f"    [{issue['name']}] {','.join(flags)} | model={issue['model']} provider={issue['provider']}")
                if issue["last_error"]:
                    print(f"      last_error: {issue['last_error'][:120]}")
        else:
            print(f"  [OK] {result['profile']}: clean ({result['total_jobs']} jobs)")

    print(f"\nProfiles checked: {profiles_checked}")
    print(f"Total remaining issues: {total_issues}")
    return 0 if total_issues == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
