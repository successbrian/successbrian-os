# Session 2026-09-17 08:02-08:24 — auto_huddle.py Morning Briefing Run

## Run 1 (FAILED — timeout)
- Command: `cd /home/successbrian && python3 scripts/auto_huddle.py 2>&1`
- Started: 2026-09-17 08:02:33
- Mode detected: `morning-briefing` | 2 rounds | Voting: False
- Active VPs: 9 (dealsdesk, enrichment-specialist, gotbackup, lyra, mavity, monetization-specialist, onetrade, real-estate-lead, vera)
- Failure: Hit 300s terminal timeout during Round 1 (only ~6 of 9 VP responses logged)
- Side effect: Created `huddle_sessions` row id=75 with status='active', topics_count=0, rounds_total=0 — ORPHANED
- Gemini: HTTP 400 "API key invalid" on every call → fell back to Ollama qwen2.5:1.5b

## Run 2 (SUCCESS)
- Started: 2026-09-17 08:08:52 (background mode, PID 13757)
- Completed: ~08:24 (exit code 0)
- Created `huddle_sessions` row id=76 with status='completed', topics_count=2, rounds_total=2
- Total messages: 21 (topic markers, 9 VP × 2 rounds, Altair synthesis)
- Summary: "☀️ Morning Briefing Huddle: 9 VPs, 2 rounds"

## Key Findings
- DB path: `/home/successbrian/ecosystem_central.db` (NOT huddle_system.db)
- Session 75 (orphan) must be cleaned up manually
- Each VP response via Ollama took ~40-50 seconds; full run ~17 min
- Gemini API key is invalid — every call falls back to Ollama (expected behavior, not an error)

## Cleanup SQL for orphaned sessions
```sql
-- First verify no live process: ps aux | grep auto_huddle
DELETE FROM huddle_messages WHERE session_id IN (
  SELECT id FROM huddle_sessions
  WHERE status='active' AND rounds_total=0
    AND created_at < NOW() - INTERVAL '30 minutes'
);
DELETE FROM huddle_agreements WHERE session_id IN (
  SELECT id FROM huddle_sessions
  WHERE status='active' AND rounds_total=0
    AND created_at < NOW() - INTERVAL '30 minutes'
);
DELETE FROM huddle_sessions
WHERE status='active' AND rounds_total=0
  AND created_at < NOW() - INTERVAL '30 minutes';
```
