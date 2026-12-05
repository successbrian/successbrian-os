# Cycle #1177 Fix Verification — Post-Filter Restore

**Date**: 2026-09-16
**Context**: After restoring `SQL_FREE_EMAIL_FILTER` in `/home/agents/workspace/cycle1177_find_apply.py` from empty string to production pattern.

## What Was Verified

| Check | Method | Result |
|-------|--------|--------|
| Workspace root filter non-empty | `grep "SQL_FREE_EMAIL_FILTER =" workspace/cycle1177_find_apply.py` | PASS — populated multiline string |
| Workspace/scripts filter non-empty | `grep "SQL_FREE_EMAIL_FILTER =" workspace/scripts/cycle1177_find_apply.py` | PASS — populated multiline string |
| Gotbackup filter non-empty | `grep "SQL_FREE_EMAIL_FILTER =" gotbackup/cycle1177_find_apply.py` | PASS — populated multiline string |
| All 9 key providers present | Ad-hoc script in `/tmp/hermes-verify-*` | 9/9 in all versions |
| All versions compile as valid Python | `ast.parse()` on filter assignment block | PASS in all versions |
| Filter regex content matches across versions | Character-level diff of filter bodies | PASS (workspace/scripts had `|ymail` variant — noted, NOT merged) |
| Cron executes workspace version | `jobs.json` prompt field check | Confirmed workspace root is execution path |
| DeepSeek balance | `check-deepseek-balance.sh` | NEGATIVE (-$0.35) — hard stop |
| Leads-found.md unchanged | Header check | 224 total, unchanged (correct — 0 leads this cycle) |

## Ad-Hoc Verification Script Pattern

Create a temp script under `/tmp/hermes-verify-*` that:
1. Reads each script version
2. Checks `SQL_FREE_EMAIL_FILTER` is not `''` or `""`
3. Checks the filter contains all 9 key providers: gmail, yahoo, hotmail, aol, outlook, live, msn, icloud, comcast
4. Compiles the filter block via `ast.parse()`
5. Reports PASS/FAIL per version + overall

Run it, capture output, then `rm` the temp file. Do not leave verification scripts in workspace directories.

## Key Lesson

After fixing ONE version, always check ALL versions. Variants can diverge with untested additions (e.g., `|ymail` in workspace/scripts regex). Prefer the proven production pattern — do not merge variant additions without testing them.

## Post-Fix Actions Taken

- ✅ Workspace root filter restored to production pattern
- ✅ Stale lock files cleaned from gotbackup-agent-output
- ✅ Second brain entry #4321 written (high confidence, verified=true)
- ✅ Knowledge bridge message #13716 broadcast (critical urgency)
- ✅ Recheck registry daily monitoring added for `cycle1177-sql-filter`
- ✅ SOUL.md updated with Cycle #1177 fix entry
- ⏳ Cycle re-run pending DeepSeek balance top-up
- ⏳ Cycle1178 safe to run (both versions verified correct)
