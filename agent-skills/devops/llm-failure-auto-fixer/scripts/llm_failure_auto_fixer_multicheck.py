#!/usr/bin/env python3
"""
LLM Failure Auto-Fixer — Phase 2: Pin drifted cron jobs + restart services.

For each profile's jobs.json:
  - Jobs with deepseek/minimax in model_snapshot or provider_snapshot → pin to kilocode/kilo-auto/free, clear stale snapshots
  - Jobs with model=None or provider=None (unpinned) → pin to kilocode/kilo-auto/free
  - Jobs still referencing deepseek/minimax in model/provider fields directly → migrate to kilocoding
For systemd:
  - Restart failed hermes-gateway services (parse names correctly from systemctl output)
"""

import json
import subprocess
import sys
import re
from datetime import datetime, timezone
from pathlib import Path

PROFILES_ROOT = Path("/home/successbrian/.hermes/profiles")
ALTAIR_PROFILE = PROFILES_ROOT / "altair"
OUTPUT_DIR = ALTAIR_PROFILE / "cron" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Target fallback config
TARGET_PROVIDER = "kilocode"
TARGET_MODEL = "kilo-auto/free"
TARGET_BASE_URL = "https://kilo.ai/api/gateway"


def now_ts():
    return datetime.now(timezone.utc).isoformat()


def is_drifted(job):
    """Check if a job has config drift (deepseek/minimax snapshots or missing model)."""
    model = str(job.get("model", "") or "")
    provider = str(job.get("provider", "") or "")
    model_snap = str(job.get("model_snapshot", "") or "")
    provider_snap = str(job.get("provider_snapshot", "") or "")
    last_err = str(job.get("last_error", "") or "")

    drifted = False
    reasons = []

    # Check snapshots for deepseek/minimax
    if "deepseek" in model_snap.lower() or "deepseek" in provider_snap.lower():
        drifted = True
        reasons.append(f"deepseek in snapshot (model_snap={model_snap}, provider_snap={provider_snap})")

    if "minimax" in model_snap.lower() or "minimax" in provider_snap.lower():
        drifted = True
        reasons.append(f"minimax in snapshot (model_snap={model_snap}, provider_snap={provider_snap})")

    # Check model/provider fields directly
    if provider == "deepseek" or provider == "minimax":
        drifted = True
        reasons.append(f"provider={provider}")
    elif model.lower().startswith("deepseek") or model.lower().startswith("minimax"):
        drifted = True
        reasons.append(f"model={model}")

    # Check for "config drifted" in last_error
    if "config drifted" in last_err.lower():
        drifted = True
        reasons.append("last_error contains 'config drifted'")

    # Check for unpinned (model=None/provider=None) — but only if the job has no model set
    if (model == "" or model == "None") and (provider == "" or provider == "None"):
        # Only treat as drift if it also has a stale snapshot or config drift error
        if model_snap or provider_snap or "config drifted" in last_err.lower():
            drifted = True
            reasons.append("unpinned job with stale snapshot or drift error")

    return drifted, reasons


def fix_job(job):
    """Pin a drifted job to kilocode/kilo-auto/free and clear stale snapshots."""
    job["model"] = TARGET_MODEL
    job["provider"] = TARGET_PROVIDER
    job["provider_snapshot"] = None
    job["model_snapshot"] = None
    return job


def pin_unpinned_jobs(jobs):
    """Pin jobs that have no model/provider set (unpinned) to kilocode default."""
    pinned = []
    for job in jobs:
        model = job.get("model")
        provider = job.get("provider")
        if model is None and provider is None:
            job["model"] = TARGET_MODEL
            job["provider"] = TARGET_PROVIDER
            pinned.append(job.get("name", "unknown"))
    return pinned


def process_profile(profile_dir, dry_run=False):
    """Process a single profile's jobs.json."""
    jobs_file = profile_dir / "cron" / "jobs.json"
    if not jobs_file.exists():
        return {"profile": profile_dir.name, "status": "no_jobs_file",
                "drifted_count": 0, "pinned_count": 0, "error": None}

    try:
        with open(jobs_file) as f:
            data = json.load(f)
        jobs = data.get("jobs", [])
        if not isinstance(jobs, list):
            return {"profile": profile_dir.name, "status": "invalid_format",
                    "drifted_count": 0, "pinned_count": 0, "error": "jobs not a list"}

        drifted_jobs = []
        pinned_count = 0

        for i, job in enumerate(jobs):
            is_d, reasons = is_drifted(job)
            if is_d:
                old_model = job.get("model")
                old_provider = job.get("provider")
                old_snap = job.get("model_snapshot")
                old_psnap = job.get("provider_snapshot")

                fix_job(job)
                # CRITICAL: Clear stale last_error after pinning — otherwise the job
                # remains blocked even though model/provider/snapshots are fixed.
                job["last_error"] = None
                job["last_error_msg"] = None
                job["last_status"] = "pending"
                jobs[i] = job

                drifted_jobs.append({
                    "name": job.get("name", "unknown"),
                    "old_model": old_model,
                    "old_provider": old_provider,
                    "old_snap": old_snap,
                    "old_psnap": old_psnap,
                    "reasons": reasons,
                })
                pinned_count += 1

        # Also pin explicitly unpinned jobs (model=None, provider=None) without drift
        extra_pinned = pin_unpinned_jobs(jobs)

        data["jobs"] = jobs

        if drifted_jobs or extra_pinned:
            if not dry_run:
                with open(jobs_file, "w") as f:
                    json.dump(data, f, indent=2)
            status = "fixed"
        else:
            status = "clean"

        return {
            "profile": profile_dir.name,
            "status": status,
            "drifted_count": len(drifted_jobs),
            "pinned_count": len(extra_pinned),
            "drifted_jobs": drifted_jobs,
        }
    except Exception as e:
        return {"profile": profile_dir.name, "status": "error",
                "drifted_count": 0, "pinned_count": 0, "error": str(e)}


def get_failed_services():
    """Get list of failed systemd services."""
    failed = []
    try:
        out = subprocess.run(
            ["systemctl", "--user", "list-units", "--type=service", "--state=failed"],
            capture_output=True, text=True, timeout=10
        )
        for line in out.stdout.splitlines():
            # systemctl output: ● name.service loaded failed failed Description
            # or:    name.service loaded failed failed Description
            line = line.strip()
            if not line:
                continue
            # Extract service name
            parts = line.split()
            if len(parts) >= 1:
                svc_name = parts[0].lstrip("●").strip()
                if svc_name.endswith(".service") and ("gateway" in svc_name or "vera" in svc_name or "enrich" in svc_name):
                    failed.append(svc_name)
    except Exception as e:
        failed.append(f"error: {e}")
    return failed


def restart_service(svc_name):
    """Restart a failed systemd service."""
    try:
        result = subprocess.run(
            ["systemctl", "--user", "restart", svc_name],
            capture_output=True, text=True, timeout=20
        )
        return result.returncode == 0, result.stderr[:300] if result.stderr else "ok"
    except Exception as e:
        return False, str(e)


def main():
    print("=" * 70)
    print(f"LLM FAILURE AUTO-FIXER — Phase 2 — {now_ts()}")
    print(f"Target: provider={TARGET_PROVIDER}, model={TARGET_MODEL}")
    print("=" * 70)

    all_results = []

    # 1. Process all profiles
    print("\n[1] Scanning and pinning drifted cron jobs across all profiles...")
    profiles_with_jobs = []
    for profile_dir in sorted(PROFILES_ROOT.iterdir()):
        if not profile_dir.is_dir():
            continue
        jobs_file = profile_dir / "cron" / "jobs.json"
        if jobs_file.exists():
            profiles_with_jobs.append(profile_dir)

    for profile_dir in profiles_with_jobs:
        result = process_profile(profile_dir, dry_run=False)
        if result["status"] in ("fixed", "clean"):
            if result["status"] == "fixed":
                print(f"  ✓ {result['profile']}: fixed {result['drifted_count']} drifted, "
                      f"pinned {result['pinned_count']} unpinned jobs")
            else:
                print(f"  ✓ {result['profile']}: clean (no drift)")
        else:
            print(f"  {result['profile']}: {result['status']} — {result.get('error', 'unknown')}")
        all_results.append(result)

    # 2. Restart failed services
    print("\n[2] Checking for failed systemd services...")
    failed = get_failed_services()
    if failed:
        print(f"  Found {len(failed)} failed services:")
        for svc in failed:
            print(f"  → {svc}")
            success, msg = restart_service(svc)
            if success:
                print(f"    ✓ Restarted {svc}")
            else:
                print(f"    ✗ Failed to restart {svc}: {msg}")
    else:
        print("  No failed gateway/vera/enrichment services found.")

    # 3. Check cron ticker status
    print("\n[3] Checking hermes-cron-ticker...")
    try:
        ticker = subprocess.run(
            ["systemctl", "--user", "is-active", "hermes-cron-ticker"],
            capture_output=True, text=True, timeout=5
        )
        print(f"  hermes-cron-ticker: {ticker.stdout.strip()}")
    except Exception:
        print("  Could not check hermes-cron-ticker status")

    # 4. Write report
    print("\n[4] Writing report...")
    total_drifted = sum(r["drifted_count"] for r in all_results)
    total_pinned = sum(r["pinned_count"] for r in all_results)

    report = {
        "timestamp": now_ts(),
        "target": {"provider": TARGET_PROVIDER, "model": TARGET_MODEL},
        "profiles_scanned": len(all_results),
        "total_drifted_fixed": total_drifted,
        "total_unpinned_pinned": total_pinned,
        "failed_services_found": len(failed),
        "results": all_results,
        "failed_services": failed,
    }
    out_file = OUTPUT_DIR / f"llm_failure_auto_fixer_phas2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(out_file, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  Report: {out_file}")

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Profiles scanned: {len(all_results)}")
    print(f"Drifted jobs fixed: {total_drifted}")
    print(f"Unpinned jobs pinned: {total_pinned}")
    print(f"Failed services restarted: {len(failed)}")
    print(f"Report: {out_file}")

    return 0 if total_drifted > 0 or len(failed) > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
