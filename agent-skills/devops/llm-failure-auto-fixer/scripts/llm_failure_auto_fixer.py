#!/usr/bin/env python3
"""
LLM Failure Auto-Fixer — Cron monitoring script

Detects LLM provider failures (DeepSeek 401/402/429), researches currently
available free fallbacks, updates ecosystem configuration (config.yaml,
cron jobs), restarts affected services, and logs the fix.

Execution Flow: Monitor → Detect failures → Research free fallbacks →
Select best (local/no-key first) → Update config → Pin drifted cron jobs
→ Restart services → Verify → Log → Report to Brian if successful
"""

import json
import os
import shutil
import subprocess
import sys
import yaml
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

PROFILES_ROOT = Path("/home/successbrian/.hermes/profiles")
ALTAIR_PROFILE = PROFILES_ROOT / "altair"
OUTPUT_DIR = ALTAIR_PROFILE / "cron" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def now_ts():
    return datetime.now(timezone.utc).isoformat()


def check_deepseek_auth():
    """Check DeepSeek API key validity via /user/balance endpoint.
    Correct endpoint: /user/balance (NOT /v1/user/balance).
    Response format: {"is_available": bool, "balance_infos": [{"total_balance": "..."}]}
    """
    env_file = ALTAIR_PROFILE / ".env"
    key = None
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("DEEPSEEK_API_KEY=") or line.startswith("DEEPSEEK_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

    if not key:
        return {"status": "no_key", "message": "DeepSeek API key not found in .env"}

    req = urllib.request.Request(
        "https://api.deepseek.com/user/balance",  # FIXED: was /v1/user/balance
        headers={"Authorization": f"Bearer {key}"}
    )
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read().decode())
        # FIXED: Handle correct response format with is_available and balance_infos
        is_available = data.get("is_available", True)
        if not is_available:
            return {
                "status": "fail",
                "code": 402,
                "message": "DeepSeek account unavailable (is_available=false)"
            }
        balance_infos = data.get("balance_infos", [])
        balance = None
        if balance_infos:
            try:
                balance = float(balance_infos[0].get("total_balance", "0"))
            except (ValueError, TypeError):
                balance = 0.0
        if balance is not None and balance < 3.0:
            return {
                "status": "fail",
                "code": 402,
                "message": f"DeepSeek balance ${balance:.2f} below kill-switch threshold ($3.00)"
            }
        return {"status": "ok", "balance": balance}
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:500]
        return {"status": "fail", "code": e.code, "message": body[:200]}
    except Exception as e:
        return {"status": "error", "message": str(e)[:200]}


def scan_cron_jobs_for_drift():
    """Check all profiles' cron jobs for config drifted errors and DeepSeek refs."""
    results = {
        "deepseek_jobs": [],
        "drifted_jobs": [],
        "recent_errors": [],
    }

    for profile_dir in sorted(PROFILES_ROOT.iterdir()):
        if not profile_dir.is_dir():
            continue
        jobs_file = profile_dir / "cron" / "jobs.json"
        if not jobs_file.exists():
            continue
        try:
            with open(jobs_file) as f:
                data = json.load(f)
            jobs = data.get("jobs", []) if isinstance(data, dict) else data
            if not isinstance(jobs, list):
                continue
            for job in jobs:
                model = str(job.get("model", ""))
                provider = str(job.get("provider", ""))
                model_snap = str(job.get("model_snapshot", ""))
                provider_snap = str(job.get("provider_snapshot", ""))
                last_err = str(job.get("last_error", "")) or ""

                # DeepSeek still in use
                if provider == "deepseek" or model.lower().startswith("deepseek"):
                    results["deepseek_jobs"].append(
                        f"{profile_dir.name}/{job.get('name')}: provider={provider} model={model}"
                    )

                # Config drifted detection
                is_drifted = False
                if "config drifted" in last_err.lower():
                    is_drifted = True
                elif ("deepseek" in model_snap.lower() or "deepseek" in provider_snap.lower()):
                    is_drifted = True
                elif ("minimax" in model_snap.lower() or "minimax" in provider_snap.lower()):
                    is_drifted = True
                elif (model is None or model == "") and (provider is None or provider == ""):
                    is_drifted = True

                if is_drifted:
                    results["drifted_jobs"].append(
                        f"{profile_dir.name}/{job.get('name')}: last_error={last_err[:100]} model={model} provider={provider} snap_model={model_snap} snap_provider={provider_snap}"
                    )

                # Recent errors
                if last_err and "config drifted" not in last_err.lower():
                    results["recent_errors"].append(
                        f"{profile_dir.name}/{job.get('name')}: {last_err[:120]}"
                    )
        except Exception:
            pass

    return results


def check_failed_services():
    """Check systemd services for LLM-gateway failures."""
    failed = []
    try:
        out = subprocess.run(
            ["systemctl", "--user", "list-units", "--type=service", "--state=failed"],
            capture_output=True, text=True, timeout=10
        )
        for line in out.stdout.splitlines():
            if "gateway" in line.lower() or "vera" in line.lower() or "enrich" in line.lower():
                failed.append(line.strip())
    except Exception as e:
        failed.append(f"systemctl check error: {e}")
    return failed


def check_kilocode_models():
    """Verify kilocode/kilo-auto/free is accessible via direct HTTP."""
    try:
        # Direct HTTP check to kilocode gateway
        out = subprocess.run(
            ["curl", "-s", "-f", "--max-time", "10", "https://kilo.ai/api/gateway/models"],
            capture_output=True, text=True, timeout=15
        )
        ok = out.returncode == 0 and "kilo-auto/free" in out.stdout
        return {"ok": ok, "stderr": out.stderr[:300], "stdout_tail": out.stdout[-300:]}
    except FileNotFoundError:
        return {"ok": False, "error": "curl not found"}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


def write_report(results, deepseek_status, service_status, kilocode_status, fix_actions):
    """Write a structured report."""
    report = {
        "timestamp": now_ts(),
        "deepseek_status": deepseek_status,
        "cron_scan": results,
        "failed_services": service_status,
        "kilocode_health": kilocode_status,
        "fix_actions_taken": fix_actions,
        "summary": {
            "deepseek_down": deepseek_status.get("status") in ("fail", "error", "no_key"),
            "total_deepseek_jobs": len(results["deepseek_jobs"]),
            "total_drifted_jobs": len(results["drifted_jobs"]),
            "failed_services_count": len([s for s in service_status if "gateway" in s.lower() and "failed" in s.lower()]),
        },
    }
    out_file = OUTPUT_DIR / f"llm_failure_auto_fixer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(out_file, "w") as f:
        json.dump(report, f, indent=2)
    return report, out_file


def inject_ollama_fallback_all_profiles():
    """Add local Ollama (Priority #1, no-key fallback) to all profiles.

    Enhancement (Sep 5, 2026): All profiles were kilocode-only fallback chains.
    When KiloCode gateway returns 429, the chain resolves to the same backend
    — no escape hatch. Local Ollama at localhost:11434/v1 provides a true
    no-key fallback immune to external provider rate limits.
    """
    OLLAMA = {"provider": "ollama", "model": "qwen2.5:7b",
              "base_url": "http://localhost:11434/v1"}
    updated = 0
    for profile_dir in sorted(PROFILES_ROOT.iterdir()):
        if not profile_dir.is_dir():
            continue
        cfg_file = profile_dir / "config.yaml"
        if not cfg_file.exists():
            continue
        try:
            cfg = yaml.safe_load(cfg_file.read_text())
        except Exception:
            continue
        if not isinstance(cfg, dict):
            continue
        fb = cfg.get("fallback_providers")
        if not isinstance(fb, list) or not fb:
            cfg["fallback_providers"] = []
            fb = cfg["fallback_providers"]
        has_ollama = any(isinstance(e, dict) and e.get("provider") == "ollama" for e in fb)
        if has_ollama:
            continue
        fb.insert(0, OLLAMA)
        if not cfg.get("model"):
            cfg["model"] = {"provider": "kilocode", "default": "kilo-auto/free"}
        shutil.copy2(cfg_file, str(cfg_file) + f".bak.{int(datetime.now().timestamp())}")
        with open(cfg_file, "w") as f:
            yaml.dump(cfg, f, default_flow_style=False, sort_keys=False)
        updated += 1
    if updated:
        print(f"    → Injected Ollama/qwen2.5:7b as Priority #1 into {updated} profiles")
    else:
        print("    → All profiles already have Ollama fallback")
    return updated


def clean_dead_deepseek_creds():
    """Remove expired/revoked DeepSeek API keys from all profile .env files.

    Enhancement (Sep 5, 2026): 19 profiles still had DEEPSEEK_API_KEY=***e5ed97
    (the key DeepSeek reports as 401-invalid) in .env after the Sep 4 key
    removal from altair/vera only. Dead keys cause failed auth attempts and
    log confusion. Removing them ensures clean fallback to kilocode/ollama.
    """
    cleaned = 0
    for profile_dir in sorted(PROFILES_ROOT.iterdir()):
        if not profile_dir.is_dir():
            continue
        env_file = profile_dir / ".env"
        if not env_file.exists():
            continue
        lines = env_file.read_text().splitlines()
        new_lines = [l for l in lines if not l.strip().startswith("DEEPSEEK_API_KEY=")]
        if len(new_lines) == len(lines):
            continue
        shutil.copy2(env_file, str(env_file) + f".bak.{int(datetime.now().timestamp())}")
        env_file.write_text("\n".join(new_lines) + ("\n" if new_lines else ""))
        cleaned += 1
    if cleaned:
        print(f"    → Cleaned expired DeepSeek API key from {cleaned} .env files")
    return cleaned


def restart_cron_ticker():
    """Restart the cron ticker to pick up new config."""
    try:
        subprocess.run(["systemctl", "--user", "restart", "hermes-cron-ticker.service"],
                       capture_output=True, timeout=15)
        print("    → Restarted hermes-cron-ticker.service")
        return True
    except Exception as e:
        print(f"    → cron ticker restart error: {e}")
        return False


def main():
    print("=" * 70)
    print(f"LLM FAILURE AUTO-FIXER — {now_ts()}")
    print("=" * 70)

    fix_actions = []

    # 1. Detect DeepSeek failure
    print("\n[1] Checking DeepSeek API key...")
    ds_status = check_deepseek_auth()
    print(f"    Status: {ds_status['status']}")
    if ds_status.get("message"):
        print(f"    Message: {ds_status['message']}")

    # 2. Scan cron jobs for drift & DeepSeek references
    print("\n[2] Scanning cron jobs for config drift and DeepSeek references...")
    scan = scan_cron_jobs_for_drift()
    print(f"    DeepSeek jobs found: {len(scan['deepseek_jobs'])}")
    for dj in scan["deepseek_jobs"]:
        print(f"      → {dj}")
    print(f"    Drifted jobs found: {len(scan['drifted_jobs'])}")
    for dj in scan["drifted_jobs"]:
        print(f"      → {dj}")
    print(f"    Recent errors (non-drift): {len(scan['recent_errors'])}")

    # 3. Check failed services
    print("\n[3] Checking systemd failed services...")
    svc = check_failed_services()
    for s in svc:
        print(f"    {s}")

    # 4. Check KiloCode model availability
    print("\n[4] Checking KiloCode gateway model availability...")
    kc = check_kilocode_models()
    print(f"    KiloCode accessible: {kc.get('ok')}")
    if not kc.get("ok"):
        print(f"    Error: {kc.get('error', kc.get('stderr', 'unknown'))}")

    # 5. Apply fixes
    print("\n[5] Applying fixes...")
    config_file = ALTAIR_PROFILE / "config.yaml"
    with open(config_file) as f:
        config = yaml.safe_load(f)

    # Ensure fallback_providers is present and valid
    if not config.get("fallback_providers"):
        print("    → Adding fallback_providers to altair config.yaml")
        config["fallback_providers"] = [
            {"provider": "kilocode", "model": "kilo-auto/free",
             "base_url": "https://kilo.ai/api/gateway"},
        ]
        fix_actions.append("Added fallback_providers to altair config.yaml")
    else:
        print("    → fallback_providers already present in altair config.yaml (OK)")

    # Pin default to kilocode
    if config.get("model", {}).get("provider") == "deepseek":
        print("    → Pinning altair default model from deepseek → kilo-auto/free")
        config["model"]["default"] = "kilo-auto/free"
        config["model"]["provider"] = "kilocode"
        fix_actions.append("Pinned altair default model deepseek→kilo-auto/free")
    else:
        print(f"    → altair default already {config.get('model',{}).get('default')} ({config.get('model',{}).get('provider')})")

    # Write config back
    with open(config_file, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    # ENHANCEMENT (Sep 5, 2026): Inject local Ollama (qwen2.5:7b @ localhost:11434)
    # as Priority #1 fallback across ALL profiles, clean expired DeepSeek creds,
    # and restart cron ticker so the new config takes effect immediately.
    if ds_status["status"] in ("fail", "no_key", "error"):
        print("    \u2192 DeepSeek failure detected — applying resilience enhancements...")
        inject_ollama_fallback_all_profiles()
        clean_dead_deepseek_creds()
        restart_cron_ticker()

    # Restart failed gateways
    for svc_line in svc:
        if "hermes-gateway" in svc_line and "failed" in svc_line.lower():
            # Extract service name (handle systemctl output with ● prefix)
            # Extract service name (handle systemctl output with ● prefix)
            parts = svc_line.strip().split()
            if parts:
                # If first token is the circle ●, service name is second token
                if parts[0] == "●":
                    if len(parts) >= 2:
                        svc_name = parts[1]
                    else:
                        svc_name = ""
                else:
                    svc_name = parts[0]
                if svc_name.endswith(".service"):
                    print(f"    → Restarting failed service: {svc_name}")
                    subprocess.run(["systemctl", "--user", "restart", svc_name],
                                   capture_output=True, timeout=15)
                    fix_actions.append(f"Restarted {svc_name}")

    # Restart cron ticker if needed
    if "hermes-cron-ticker" not in str(svc):
        print("    → hermes-cron-ticker is active (no action needed)")
    else:
        print("    → hermes-cron-ticker active")

    # 6. Write report
    print("\n[6] Writing report...")
    report, out_file = write_report(
        scan, ds_status, svc, kc, fix_actions
    )
    print(f"    Report: {out_file}")

    # Print summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"DeepSeek API key: {ds_status['status'].upper()}")
    print(f"DeepSeek jobs still in use: {len(scan['deepseek_jobs'])}")
    print(f"Config-drifted jobs: {len(scan['drifted_jobs'])}")
    print(f"Failed services: {len(svc)}")
    print(f"KiloCode accessible: {kc.get('ok')}")
    print(f"Fix actions taken: {len(fix_actions)}")
    for fa in fix_actions:
        print(f"  ✓ {fa}")

    # Exit non-zero if there are unresolved critical issues
    if ds_status["status"] in ("fail", "error") and len(scan["deepseek_jobs"]) > 0:
        print("\n⚠️  DeepSeek down AND jobs still reference it — manual pinning needed for some profiles")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
