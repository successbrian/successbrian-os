# Cycle #1177 Sep 20 — Deployment Verification Incident

## Incident Summary

The `.gov` name-fragment exception was documented as "Deployed Sep 19 across all 6 script copies" in the `gotbackup-lead-operations` skill. However, on Sep 20, the workspace version (`/home/agents/workspace/cycle1177_find_apply.py`) still had the OLD ordering — `local.isdigit()` at line 237 BEFORE `.gov` name-fragment at line 264 — making the exception inert for all numeric local-part `.gov` emails (employee IDs like `2546@elpasotexas.gov`).

## Evidence

**Workspace script** (`/home/agents/workspace/cycle1177_find_apply.py`):
- Line 237: `if len(local) < 2 or local.isdigit(): return True` — REJECTS FIRST
- Line 264: `if re.search(r'@.*\\.gov$', email, re.I):` — EXCEPTION AFTER ISDIGIT
- Result: ALL numeric `.gov` emails (2546, 1864, 2185 @ elpasotexas.gov) rejected before exception can fire

**Live DB confirmation (Sep 20 cycle)**: 0/545 verified from 545+ candidates. ALL 11 sources returned 100% rejection. Many rejected emails had numeric `@elpasotexas.gov` addresses — exactly the pattern the exception was supposed to fix.

## Root Cause

Deployment was documented in skill notes but never verified against actual file state on disk. Three script copies exist and can diverge silently:
1. `/home/agents/workspace/cycle1177_find_apply.py` — NOT patched (cron target)
2. `/home/agents/workspace/scripts/cycle1177_find_apply.py` — unknown state
3. `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py` — unknown state

## Detection Pattern

When a skill or guide says a fix was "deployed":
1. Read the ACTUAL script file cron will execute (check `cron/jobs.json` for the prompt/script path)
2. Verify the fix is present at the expected line numbers
3. Verify the ORDERING is correct (e.g., `.gov` exception BEFORE `isdigit()`)
4. Check all three script copies for alignment

## Verification Command

```bash
# Check the actual cron target script
grep -n "isdigit\|.gov\|name_fragment" /home/agents/workspace/cycle1177_find_apply.py

# Check cron target path
cat /home/successbrian/.hermes/profiles/altair/cron/jobs.json | python3 -c "import json,sys; [print(j.get('prompt','')) for j in json.load(sys.stdin).get('jobs',[])]"
```

## Impact

This gap caused the Sep 20 cycle to produce ZERO verified leads despite:
- SQL_FREE_EMAIL_FILTER being correctly populated (the Sep 16 fix held)
- `.gov` exception code existing in the file (just in wrong order)
- Viable records existing deep in DB (cslb: 10K+ fresh non-free)

## Resolution

Action items filed in `public.action_items`:
- FIX `.gov` exception ordering — move before `isdigit()` in all 3 copies
- Verify after deployment by reading actual file state
- Add this pitfall to `gotbackup-lead-operations` skill (done)
