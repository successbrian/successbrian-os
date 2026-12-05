#!/usr/bin/env python3
"""LLM Failure Auto-Fixer Verification Script

Verifies the auto-fixer changes were applied correctly following the
2026-09-04 session where 1219 DeepSeek 402 errors were resolved.

Usage: python3 verify_llm_fixer.py
"""

import json
import subprocess
import sys
from datetime import datetime


def check_config_no_deepseek():
    """Check that global config.yaml no longer has DeepSeek base_url."""
    print("1. Checking global config.yaml for DeepSeek base_url removal...")
    with open("/home/successbrian/.hermes/config.yaml", "r") as f:
        config_content = f.read()

    has_deepseek_baseurl = "base_url: https://api.deepseek.com/v1" in config_content
    has_kilocode_provider = "provider: kilocode" in config_content
    has_kilo_auto_free = "default: kilo-auto/free" in config_content
    has_fallback_providers = "fallback_providers:" in config_content

    results = {
        "deepseek_baseurl_removed": not has_deepseek_baseurl,
        "kilocode_provider_present": has_kilocode_provider,
        "kilo_auto_free_default": has_kilo_auto_free,
        "fallback_providers_present": has_fallback_providers,
    }

    print(f"   DeepSeek base_url removed: {not has_deepseek_baseurl}")
    print(f"   kilocode provider present: {has_kilocode_provider}")
    print(f"   kilo-auto/free default: {has_kilo_auto_free}")
    print(f"   fallback_providers section: {has_fallback_providers}")

    return results


def check_kilocode_gateway():
    """Check Kilocode gateway health and model count."""
    print("\n2. Checking Kilocode gateway health...")
    try:
        result = subprocess.run(
            ["curl", "-s", "--max-time", "10",
             "https://api.kilo.ai/api/gateway/models"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0 and result.stdout:
            data = json.loads(result.stdout)
            if isinstance(data, dict) and "data" in data:
                model_count = len(data["data"])
                print(f"   Kilocode gateway reachable - {model_count} models available")
                return {
                    "kilocode_reachable": True,
                    "kilocode_model_count": model_count,
                }
        print("   Kilocode gateway unreachable or unexpected format")
        return {"kilocode_reachable": False}
    except Exception as e:
        print(f"   Error checking Kilocode: {e}")
        return {"kilocode_reachable": False}


def check_altair_gateway():
    """Check altair profile hermes gateway is running."""
    print("\n3. Checking altair profile hermes gateway...")
    result = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=10)
    altair_count = 0
    for line in result.stdout.split("\n"):
        if "hermes" in line.lower() and ("--profile altair" in line or "-p altair" in line or "profiles/altair" in line):
            altair_count += 1

    print(f"   altair profile processes: {altair_count}")
    return {"altair_gateway_running": altair_count > 0}


def main():
    print("=== LLM Failure Auto-Fixer Verification ===")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print()

    results = {}

    # Run all checks
    results.update(check_config_no_deepseek())
    results.update(check_kilocode_gateway())
    results.update(check_altair_gateway())

    # Summary
    print("\n" + "="*50)
    print("VERIFICATION SUMMARY")
    print("="*50)

    all_pass = all(results.values())
    for key, value in sorted(results.items()):
        status = "PASS" if value else "FAIL"
        print(f"  {status}: {key}")

    print(f"\nOverall: {'ALL CHECKS PASSED ✅' if all_pass else 'SOME CHECKS FAILED ❌'}")
    print(f"Total checks: {len(results)}, Passed: {sum(results.values())}/{len(results)}")

    sys.exit(0 if all_pass else 1)


if __name__ == '__main__':
    main()