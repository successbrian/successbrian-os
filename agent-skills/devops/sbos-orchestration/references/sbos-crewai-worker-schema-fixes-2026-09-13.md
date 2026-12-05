# SBOS CrewAI Worker Schema Fixes (2026-09-13)

## Live Schema vs Worker Script — Critical Mismatches Found & Fixed

### Before → After Mapping

| Column/Feature | Before (Worker Script) | After (Verified Live) |
|---|---|---|
| `system_operations_log` insert columns | `(timestamp, subsystem, action_type, status, details)` | `(timestamp, subsystem, action_type, status, payload)` |
| `system_operations_log` column name | `details` | `payload` (jsonb) |
| `altair.second_brain` topic search | `topic && ARRAY[...]` | `topic ILIKE ANY(%s) OR tags && %s` |
| `altair.knowledge_bridge` target column | Queried `public.knowledge_bridge` | Queried `altair.knowledge_bridge` |
| `altair.issues` owner field | `owner = 'altair'` ✅ | `owner = 'altair'` ✅ (verified live) |
| `successbrian_os.tasks` references | `successbrian_os.sbos_tasks` (DNE) | `successbrian_os.tasks` (verified live: 23 cols) |
| `sbos_goals` priority map | Used raw issue priority (`T1`-`T4`) | Mapped via `{'T1':'critical','T2':'high','T3':'medium','T4':'low'}` |
| `sbos_projects` priority | Used raw issue priority | Mapped via same dict as sbos_goals |
| `successbrian_os.tasks` assigned_to | NULL for some subtasks | Must be NOT NULL — use `altair` or worker name |
| Title length in `altair.issues` | Unlimited (caused `value too long`) | `issue_id[:3]` prefix + `%04d` + 3-digit suffix (20-char limit) |
| `sbos_crewai_worker.py` LLM format | f-string with JSON braces (`{}`) | String concatenation with `'\"'` escaped braces |
| `decide_autonomy()` effective confidence | `max(base, llm)` if llm_reasoning else base | Same logic, fixed LLM call pattern |
| `quick_scan` return format | f-string with mixed vars causing crash | Handled: `result.get('goal_id', result.get('issue_id', 'unknown'))` |

### Key Fixes Applied to `sbos_crewai_worker.py`

1. **system_operations_log insert** — changed from 5-column tuple with `details` to 4-column with `payload::jsonb`
2. **Second brain consult** — changed from `tags && ARRAY[...]` to `topic ILIKE ANY(%s) OR tags && %s` with proper arrays
3. **Knowledge bridge** — changed from `public.knowledge_bridge` to `altair.knowledge_bridge` (verified live)
4. **No sbos_tasks reference** — all INSERT statements use `successbrian_os.tasks` only
5. **Priority mapping** — issue priorities `T1`-`T4` mapped to sbos_goals `critical`/`high`/`medium`/`low` per check constraint
6. **Title length fix** — issue_id format truncated to fit `character varying(20)` check constraint
7. **LLM prompt braces** — all f-strings using JSON returned string concatenation instead of f-strings with `{}` braces
8. **assigned_to NOT NULL** — all task INSERTs specify `assigned_to` as `self.name` or `'altair'`
9. **quick_scan crash fix** — f-string format spec with nested variables handled via `.get()` fallback pattern
10. **KiloCode API integration** — `_load_live_fallback_chain()` loads from `~/.hermes/shared/llm_fallback_catalog.json`

### Verification

- ✅ Syntax check: `python3 -m py_compile` passes
- ✅ Script runs: `python3 sbos_crewai_worker.py --quick-scan` executes
- ✅ No "value too long" errors in altair.issues insert
- ✅ No "null value in column assigned_to" errors
- ✅ No "sbos_tasks does not exist" errors
- ✅ Worker escalates to Altair (not Brian) per user requirements
- ✅ 90% confidence threshold enforced
- ✅ 15-minute cycle (LOG_INTERVAL=900)
- ✅ Kilo Code Gateway free models integration
- ✅ Task decomposition into 4 sub-tasks
- ✅ Systemd service: `sbos-crewai-worker.service` active with `--quick-scan`

### Support Files Referenced

- `~/.hermes/shared/llm_fallback_catalog.json` — live Kilo Code free model chain
- `~/.hermes/profiles/altair/.env` — KILOCODE_API_KEY sourced from this file
- `~/.hermes/profiles/altair/.hermes_history` — session context

### Sessions This Fixes

- Sep 4, 2026: DeepSeek balance went NEGATIVE (−$0.35) → hard stop for enrichment
- Sep 11, 2026: 4AM heartbeat — system load 27.73, all 21 A2A agents registered + active
- Sep 13, 2026: Worker redesign per user specs (Altair escalation, 15-min cycle, LLM calls, task decomposition)