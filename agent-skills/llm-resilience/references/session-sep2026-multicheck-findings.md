# Multi-Profile Config Drift — Sep 2026 Session Finding

## Summary

Config drift from the DeepSeek→Kilocode transition was **fleet-wide**, not
isolated to the altair profile. Found 85 drifted + 204 unpinned + 42 partial-pin
cron jobs across 24 profiles on Sep 4, 2026.

## Root Cause

When the global default model changed from DeepSeek to Kilocode (kilo-auto/free),
cron jobs across ALL profiles that had `model_snapshot` or `provider_snapshot`
referencing `deepseek` or `minimax` began failing with:

```
RuntimeError: Skipped to prevent unintended spend: global inference config
drifted since this job was pinned to deepseek/deepseek-v4-pro
```

The original `pin_drifted_jobs()` in the `llm-failure-auto-fixer` skill only
scanned the **altair** profile's `jobs.json`. The actual drift spanned 24 profiles.

## Drift Categories Found

| Category | Count | Detection | Fix |
|----------|-------|-----------|-----|
| Snapshot drift | 48 | model_snapshot/provider_snapshot contains "deepseek" or "minimax" | Set to null, pin to kilocode/kilo-auto/free |
| Fully unpinned | 204 | model=None AND provider=None | Set model=kilo-auto/free, provider=kilocode |
| Partial pin | 42 | model set but provider=None | Set provider=kilocode |

## Key Pitfall: Partial-Pin Detection

Jobs can have `model="kilo-auto/free"` (correct) but `provider=None` (missing).
The original check `model is None and provider is None` does NOT catch this —
it only catches fully unpinned jobs.

**Fix code:**
```python
elif model is not None and provider is None:
    job["provider"] = "kilocode"
```

This caught 42 additional jobs (19 in altair, 22 in dealsdesk, 1 in real-estate-lead).

## Multi-Profile Scan Function

Added `pin_drifted_jobs_all_profiles()` to the skill script:
```python
from pathlib import Path
PROFILES_ROOT = Path("/home/successbrian/.hermes/profiles")

for profile_dir in sorted(PROFILES_ROOT.iterdir()):
    if not profile_dir.is_dir():
        continue
    jobs_file = profile_dir / "cron" / "jobs.json"
    if not jobs_file.exists():
        continue
    # Scan and pin each profile's jobs
```

## Affected Profiles

altair (22+35+19), dealsdesk (23+51+22), real-estate-lead (2+2+1),
vera (1+3+0), oliabo-lead (2+0+0), oliabo-edina (0+70+0),
plus 18 other profiles with unpinned/partial-pin jobs.

## DeepSeek Key Discrepancy

- `~/.config/deepseek_key` → invalid (HTTP 401 "Authentication Fails")
- `~/.hermes/profiles/altair/.env` → valid (HTTP 200, balance ~$1.39)
- Key belongs to InstantlyClaw.com. Balance critically low.

## Non-LLM Failure: hermes-gateway-dealsdesk.service

Fails with "No bot token configured" (Telegram). Config.yaml has the token
but systemd override doesn't pass it as env var. Not an LLM issue.

## Verification

```bash
# All 24 profiles should have 0 deepseek/minimax refs and 0 unpinned jobs
python3 /home/agents/workspace/final_verification.py
```
