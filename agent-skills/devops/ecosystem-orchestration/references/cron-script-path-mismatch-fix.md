# Cron Script Path Mismatch — Symlink Fix Pattern (Aug 28 2026)

## The Signal

A cron job runs on schedule but fails with "Script not found: /expected/path/script.py" — the script EXISTS at a different location. The cron configuration has a hardcoded path that doesn't match where the script actually lives.

## Diagnostic

```bash
# 1. Find where the script ACTUALLY lives
find / -name "script_name.py" 2>/dev/null | grep -v ".bak\|.backup\|__pycache__"

# 2. Check the cron job's expected path (from jobs.json or crontab)
# 3. Verify the mismatch
ls -la /expected/path/script.py  # No such file
ls -la /actual/path/script.py    # Exists
```

## Fix Pattern — Symlink (Fastest, Safest)

```bash
# Create symlink from expected location to actual script
ln -sf /actual/path/script.py /expected/path/script.py

# Verify
ls -la /expected/path/script.py
# lrwxrwxrwx ... /expected/path/script.py -> /actual/path/script.py

# Test it works
python3 /expected/path/script.py --help  # or whatever dry-run flag
```

## Why Symlink Over Config Edit

- **Zero-downtime**: No need to reload cron or restart services
- **Non-destructive**: Original config unchanged, easy to rollback (`rm /expected/path/script.py`)
- **Transparent**: Both paths work; future config edits can point to either
- **Speed**: 30-second fix vs 5+ minutes to trace config, edit, reload, verify

## Real Example (Aug 28 2026)

**Job:** `altair-research-broadcaster` (runs every 15 min)
**Expected:** `/home/agents/workspace/research-broadcaster.py`
**Actual:** `/home/successbrian/workspace/scripts/research-broadcaster.py`
**Failure:** "Script not found" every 15 min since job creation (Aug 27)
**Fix:** `ln -sf /home/successbrian/workspace/scripts/research-broadcaster.py /home/agents/workspace/research-broadcaster.py`
**Result:** Immediately unblocked — next run processed 45 research ideas

## Pitfall: `/home/agents/workspace/` Directory Exists

The expected directory `/home/agents/workspace/` EXISTS and is a real directory (not a symlink). The script file was just missing from it. This is NOT a "directory missing" issue — it's a "file missing from existing directory" issue.

## Prevention

When adding a new cron job via Hermes `jobs.json`:
1. Verify the `script` field points to an existing file: `ls -la $(jq -r '.jobs[] | select(.name=="jobname") | .script' jobs.json)`
2. If the script is in a user workspace (e.g., `/home/successbrian/workspace/scripts/`), consider symlinking to the expected path in the job config, OR update the job config to use the actual path
3. Test-run the script from the expected path before enabling the cron

## Related

- `cron-missing-scripts-diagnostic.md` — for completely missing cron entries (different root cause)
- `cron-30-analysis-queries.md` — for the :30 analysis cron which had wrong DB/table references in its prompt