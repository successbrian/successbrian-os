# Sep 7, 2026 — Cron Drift Fix Session

## Issue
`llm_failure_auto_fixer.py` crashed with `'NoneType' object is not subscriptable` during cron drift pinning. The job `Company Target Fit Enrichment` (id `4e1fb30bb7ef`) had:
- `model: null`
- `provider: null`
- `provider_snapshot: "kilocode"`
- `model_snapshot: "minimax/minimax-m2.7:free"`

The script reported "No drifted jobs found" in Phase 2, then failed in Phase 3 with the NoneType error when trying to fix the very job it had just claimed was clean.

## Manual Fix
Patched `~/.hermes/profiles/altair/cron/jobs.json` directly:
```json
"model": "kilo-auto/free",
"provider": "kilocode",
"provider_snapshot": null,
"model_snapshot": null,
```

Then restarted `hermes-cron-ticker.service` and re-ran the auto-fixer. Post-run status: SUCCESS, 0 issues.

## Verification
Created `/tmp/hermes-verify-cron-drift.py` to scan all 286 jobs independently. Confirmed:
- Target job pinned correctly
- No other drifted jobs found
- Script self-report is not authoritative

## Lesson
Always verify cron drift with an independent scan after running the auto-fixer. The script’s self-report can claim "0 drifted" while drift still exists.
