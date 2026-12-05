# Auto-Huddle Technical Details

## Runtime Constraints
- **Expected duration**: 15-20 minutes for 9 VPs × 2 rounds
- **Foreground timeout limit**: 600s (configurable via `timeout` parameter)
- **Background execution**: Must use `terminal(background=true)` with `timeout >= 1800s`
- **Process tracking**: Session IDs from `terminal(background=true)` do NOT persist across turns in cron mode. Use `ps aux | grep auto_huddle` and DB polling instead.

## Schema Mismatch (Critical Bug)
- **Table**: `huddle_sessions`
- **Columns**: id, left_agent, right_agent, status, created_at, topics_count, rounds_total, summary
- **Code bug**: Line 77 of `auto_huddle.py` queries `rounds_completed` which DOES NOT EXIST
- **Fix**: Replace `rounds_completed` with `rounds_total` in the query

## Ollama Fallback Limitations
- **Default model**: `qwen2.5:1.5b` at 150 max tokens → near-garbage VP responses
- **Required minimum**: 500+ tokens for meaningful deliberation content
- **Token cap**: `max_tokens` parameter in `call_kilocode()` controls this

## DeepSeek API Failure Mode
- **Issue**: DeepSeek consistently returns HTTP 400/401 in this environment
- **Impact**: Forces Ollama fallback for every VP call
- **Mitigation**: Check API health before running: `curl -s https://api.deepseek.com/user/balance`

## Process Tracking in Cron Mode
- Background processes started with `terminal(background=true)` lose their session_id after the turn ends
- Alternative: `ps aux | grep auto_huddle` to locate running PIDs
- Alternative: `sqlite3 ecosystem_central.db "SELECT status FROM huddle_sessions ORDER BY id DESC LIMIT 1"` for DB state
- Alternative: `tee` output redirection to `/tmp/huddle.log` for post-mortem

## Verification Checklist (Post-EXECUTION)
1. Session status: `sqlite3 ecosystem_central.db "SELECT id, status, rounds_total FROM huddle_sessions ORDER BY id DESC LIMIT 3"`
2. Message count: `sqlite3 ecosystem_central.db "SELECT COUNT(*) FROM huddle_messages WHERE session_id=N"`
3. VP response completeness: Expect 9 unique agents per round
4. Session state transition: Should move from `active` → `completed`
5. Log file: Check `/tmp/huddle.log` if available