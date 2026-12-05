#!/usr/bin/env python3
"""Verify KiloCode sync script integrity and config freshness.

Checks:
1. No '***' auth placeholder in either sync script copy (the Aug 28 auth bug)
2. Both script copies use the real api_key in Bearer header
3. No stale model references in any profile config.yaml (models that went paid/offline)
4. KILOCODE_API_KEY is present in at least one profile .env
5. kilocode-gateway.json config: all free models have pricing <= 0 (not > 0)
   — accounts for -1 (unlimited/included) used by auto-router models

Usage: python3 verify-kilocode-sync.py
Exit 0 = all pass, Exit 1 = issues found
"""
import json, os, glob, sys
from pathlib import Path

errors = []
warnings = []

# --- 1 & 2: Sync script auth integrity ---
script_paths = [
    "/home/agents/workspace/scripts/kilocode-model-sync.py",
    "/home/successbrian/.hermes/scripts/kilocode-model-sync.py",
]
for script_path in script_paths:
    if not os.path.exists(script_path):
        warnings.append(f"Script not found: {script_path}")
        continue
    src = Path(script_path).read_text()
    if "Bearer ***" in src:
        errors.append(f"AUTH BUG: {script_path} — hardcoded 'Bearer ***' placeholder (not using api_key)")
    elif "Bearer {api_key}" in src:
        pass  # Good
    else:
        errors.append(f"WARN: {script_path} — Bearer token pattern not recognized, verify manually")

# --- 3: Stale model references in config.yaml files ---
STALE_MODELS = [
    "z-ai/glm-5.2:free",                  # went paid Aug 19, fully removed from API Aug 28
    "kwaipilot/kat-coder-pro-v2.5:free",  # went paid Jul 24
    "poolside/laguna-m.1:free",            # removed from free tier
    "tencent/hy3:free",                    # REMOVED from API entirely Aug 31
]
stale_found = False
for config_path in glob.glob("/home/successbrian/.hermes/profiles/*/config.yaml"):
    with open(config_path) as f:
        content = f.read()
    for stale in STALE_MODELS:
        if stale in content:
            profile = config_path.split("/")[-2]
            errors.append(f"STALE REF: {profile}/config.yaml still references '{stale}'")
            stale_found = True
if not stale_found:
    print("OK: No stale model references in profile config.yaml files")

# --- 3b: Check for kilo/ prefix bug ---
for config_path in glob.glob("/home/successbrian/.hermes/profiles/*/config.yaml"):
    with open(config_path) as f:
        content = f.read()
    if "kilo/nvidia/" in content or "kilo/kilo-auto/" in content:
        profile = config_path.split("/")[-2]
        errors.append(f"BAD PREFIX: {profile}/config.yaml — model string has 'kilo/' prefix (should use provider: kilocode)")

# --- 4: API key presence ---
key_found = False
for env_path in glob.glob("/home/successbrian/.hermes/profiles/*/.env"):
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if "KILOCODE_API_KEY=" in line and line.split("=", 1)[1].strip():
                    key_found = True
                    break
if not key_found:
    errors.append("KILOCODE_API_KEY not found in any profile .env")

# --- 5: Validate free model pricing in kilocode-gateway.json (Sep 3, 2026) ---
# Auto-router models (kilo-auto/*) use pricing = -1 (unlimited/included), NOT 0 (free).
# The correct check is cost > 0 — anything positive is charged.
# A naive != 0 check would falsely flag -1 models as paid.
CONFIG_FILE = Path("/home/agents/workspace/config/kilocode-gateway.json")
if CONFIG_FILE.exists():
    try:
        cfg = json.loads(CONFIG_FILE.read_text())
        free_models = cfg.get("free_models", [])
        for m in free_models:
            pricing = m.get("pricing", {})
            prompt_cost = float(pricing.get("prompt", 0))
            completion_cost = float(pricing.get("completion", 0))
            if prompt_cost > 0 or completion_cost > 0:
                errors.append(
                    f"PRICING MISMATCH: {m['id']} is in free_models but has charged pricing "
                    f"(prompt={prompt_cost}, completion={completion_cost})"
                )
        if not any(e.startswith("PRICING MISMATCH") for e in errors):
            print(f"OK: All {len(free_models)} free models have valid pricing (0 = free, -1 = unlimited)")
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        errors.append(f"Config parse error for {CONFIG_FILE}: {e}")
else:
    warnings.append(f"Config file not found: {CONFIG_FILE}")

# --- Report ---
print("\n=== KiloCode Sync Verification ===")
if warnings:
    print("Warnings:")
    for w in warnings:
        print(f"  WARNING: {w}")
if errors:
    print("Issues found:")
    for e in errors:
        print(f"  FAIL: {e}")
    sys.exit(1)
else:
    print("OK: All checks passed")
    sys.exit(0)
