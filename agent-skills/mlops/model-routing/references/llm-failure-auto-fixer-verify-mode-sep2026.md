# LLM Failure Auto-Fixer Verify Mode (Sep 4–5, 2026)

## Session Findings

### State at 04:01 UTC Sep 5
- DeepSeek: `auth_failed` (HTTP 401, standing order since Sep 2)
- KiloCode fallbacks: 4/4 spot-check models working
- Config.yaml: 31 fallback providers, 0 DeepSeek refs, default = `kilo-auto/free`
- Cron drift: 0 jobs with `deepseek`/`minimax` snapshots, 0 `config drifted` errors
- Previous Phase 2 fix: 22 drifted dealsdesk jobs pinned across 24 profiles — verified clean

### jobs.json Structure
`jobs.json` is `{jobs: [...], updated_at: ...}`.
- Top-level is a dict with `jobs` list and `updated_at` timestamp.
- Do NOT iterate top-level as a flat list; use `data.get('jobs', [])`.
- Error from wrong assumption: `AttributeError: 'list' object has no attribute 'get'`

### Non-LLM Findings Discovered During Monitor
These are out of scope for LLM failure auto-fixer:
- `hermes-gateway-dealsdesk.service` failed since Sep 4 19:36 CDT: `telegram: No bot token configured` (exit 78/CONFIG)
- 17 cron jobs: `RuntimeError: cannot schedule new futures after interpreter shutdown` (Python asyncio runtime errors)
- 3 cron jobs: script path resolves outside scripts directory
- 1 cron job: SQLite WAL-reset corruption bug warning (informational, not failure)

### Verify Mode Decision
When fallback chain is already healthy and cron drift is 0, respond with `[SILENT]` rather than running full fix workflow. This prevents redundant work and unnecessary Brian notifications.
