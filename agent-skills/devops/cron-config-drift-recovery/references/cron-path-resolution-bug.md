# Cron Job Script Path Resolution Bug

**Date**: 2026-09-16
**Affected job**: SBOS Portfolio Evaluator (cron ID: 5d2542d40303)
**Session**: Altair cron job review, Sep 16 2026

## Problem

Cron job `5d2542d40303` had `script: "scripts/sbos_portfolio_evaluator.py"` (relative) with `workdir: "/home/successbrian"`. The Hermes cron gateway resolved this as `/home/agents/workspace/scripts/sbos_portfolio_evaluator.py` instead of `/home/successbrian/scripts/sbos_portfolio_evaluator.py`.

## Symptom

```
Script not found: /home/agents/workspace/scripts/sbos_portfolio_evaluator.py
```

The script actually existed at `/home/successbrian/scripts/sbos_portfolio_evaluator.py` (3021 bytes, executable). This job has been failing since at least Sep 2, 2026 — at least 9 error logs in the output directory.

## Root Cause

The cron gateway resolves relative `script` paths by prepending a default base directory (`/home/agents/workspace/`) rather than using the job's configured `workdir` field (`/home/successbrian`).

## Fix Applied

Changed `cron/jobs.json` line 11427:

```diff
-      "script": "scripts/sbos_portfolio_evaluator.py",
+      "script": "/home/successbrian/scripts/sbos_portfolio_evaluator.py",
```

## Verification

- Script exists and is executable: ✅
- Script runs cleanly (exit 0, stdout: "Seeded $100.00 paper allocation across 5 buckets"): ✅
- jobs.json still valid JSON: ✅
- 83 OTHER cron jobs also use relative paths — systemic issue flagged, not individually fixed

## Broader Impact

With 324 cron jobs in jobs.json, many using relative script paths, this path resolution bug could affect any of them. Jobs with `workdir: "/home/successbrian"` and relative `script` fields are all candidates. Automated audit via `scripts/verify-cron-paths.py`.

## Contrast with Symlink Bug

This is distinct from the symlink path validation bug (Pitfall #6 in this skill). The symlink bug requires the script to be IN `/home/agents/workspace/scripts/` but linked to external files. This bug occurs with plain relative paths where the workdir is set correctly but the gateway ignores it.

**Overlap**: Both bugs produce "Script not found" errors pointing at `/home/agents/workspace/scripts/...`. The diagnostic difference: symlink bug shows `Blocked: script path resolves outside the scripts directory`; relative path bug shows `Script not found`.