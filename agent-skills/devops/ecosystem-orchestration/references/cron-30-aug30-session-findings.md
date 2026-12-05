# :30 Analysis Session Findings — Aug 30 2026 (15:30 run)

Real discoveries from a single :30 analysis run that extend `cron-30-analysis-queries.md` and the SKILL.md body. These are the specific gotchas that cost tool calls.

## 1. SQL: `ORDER BY` cannot reference SELECT-list alias in this PG version

**Symptom:** `ERROR: column "cnt" does not exist` (or `cnt_24h`, `last_24h`, etc.) when the SELECT list uses `COUNT(*) as cnt_24h` and the ORDER BY sorts by `cnt_24h DESC`.

**Fix:** Either:
- Repeat the expression: `ORDER BY COUNT(*) DESC`
- Wrap in subquery: `SELECT * FROM (SELECT ... AS cnt FROM ...) ORDER BY cnt DESC`

**Why this session burned 2 calls:** First attempt used the alias, failed, had to re-issue with the expression. Always use the expression form first when porting query snippets.

## 2. SQL: `successbrian_outbox` is in `ecosystem_central` schema (NOT `leads_db`)

Confirmed Aug 30 2026:
- `leads_db.successbrian_outbox` → "relation does not exist" (table is NOT in leads_db)
- `ecosystem_central.successbrian_outbox` → EXISTS, 22,000+ rows

The cron prompt's "leads_db" instruction is wrong. Skip directly to `ecosystem_central` and skip the `\dt` discovery.

## 3. SQL: `successbrian_outbox` columns (verified Aug 30 2026)

```sql
\d+ ecosystem_central.successbrian_outbox
```

| Column | Type | Notes |
|--------|------|-------|
| `id` | bigint | PK |
| `agent` | text | **NOT** `from` (reserved word) |
| `message_text` | text | **NOT** `text` |
| `urls` | text | JSON-encoded list as text |
| `priority` | integer | default 2 |
| `telegram_message_id` | bigint | NULL = not delivered, set = delivered |
| `telegram_chat_id` | bigint | |
| `created_at` | timestamptz | |

**No `sent_at` column.** Delivery status is `telegram_message_id IS NOT NULL`.

**No `status` column.** The cron prompt's reference to "sent_at" and "status" is fabricated.

## 4. The dual-outbox table reality (updated)

The original `cron-30-analysis-queries.md` mentions `successbrian_os.outbox` as a "source-side outbox" — but in this Aug 30 2026 session, the live data is in **`ecosystem_central.successbrian_outbox`** (the public-schema table). The `successbrian_os.outbox` referenced in the older doc may not exist in this DB. When in doubt:

```sql
-- Find which outbox tables actually exist
SELECT schemaname, tablename FROM pg_tables
WHERE tablename LIKE '%outbox%' OR tablename LIKE '%successbrian%';
```

## 5. agent='meghan-alpha' is the live spelling (confirmed)

The `meghan-alpha` agent is alive and producing 8,640 outbox rows/24h (~6/min) as of Aug 30 15:30. The older `meghan` rows are 8 days stale. The `meghan-alpha-kilocode` variant is referenced in `cron-30-analysis-queries.md` but does NOT appear in the outbox — only the canonical `meghan-alpha` does.

## 6. DealsDesk: agent alive, eBay API rate-limited (Aug 30 2026 14:38+)

`dealsdesk-agent.service` is RUNNING and healthy but stuck in rate-limit backoff:

```bash
journalctl -u dealsdesk-agent --since "1 hour ago" | grep "Rate limited"
# Aug 30 14:38:55 → 14:46:28 (continuous, 15s backoffs)
# Final: "New: 0 | Total hits: 0 | Scanned: 23"
```

- 0 outbox messages from dealsdesk in 24h (last was Aug 29 13:33)
- BUT: 501 new `marketplace_listings` rows today (0 steal/insane tier — recent tier-normalization reclassification)
- Root cause: eBay Browse API rate limit on `BrianLat-aiprofit-PRD-...` credential pair (matches the Aug 28 `deal_hunter.py` 429 pattern documented in `cron-30-analysis-queries.md`)

**Detection pattern (proven):** `agent='dealsdesk' AND created_at > NOW() - INTERVAL '24 hours'` returns 0 = API blocked. Don't assume agent is dead — verify in `journalctl -u dealsdesk-agent`.

## 7. AnythingLLM: API is broken (workspaces = 0, API keys = 0)

As of Aug 30 2026:
- Service running (port 3000, PID 34592)
- `GET /api/v1/health` returns HTML (the React SPA shell), not JSON
- `sqlite3 storage/anythingllm.db "SELECT * FROM workspaces"` → 0 rows
- `sqlite3 storage/anythingllm.db "SELECT * FROM apikeys"` → 0 rows
- The `users` table has 10+ rows but no workspaces are linked to them

**This is a NEW state vs the SKILL.md claim** "15 workspaces including agent-ecosystem" — that claim is from earlier in August. The DB has been wiped or re-initialized since.

**Implication for the `agent-ecosystem` workspace** (the single "war room" where Altair/Meghan/DealsDesk look for hot news per the SKILL.md): the workspace itself is gone, so Meghan's "context unavailable" reports are real — the workspace she expects doesn't exist.

**Quick health probe:**
```bash
curl -s -m 5 http://127.0.0.1:3000/api/v1/health 2>/dev/null | head -c 200
# If you see "<!DOCTYPE html>" the API is broken
```

## 8. deals-api service: stable now, but crash-loop history matters

- Currently: PID 46843, running since Aug 27 16:32 (2+ days stable)
- Memory: 5.3M (suspiciously low for a Python service)
- Crash history: 6,897+ restarts on Aug 27
- The crash loop self-resolved; flag in the report but don't try to "fix" what's stable

## 9. Load average 47: Ollama llama-server culprit (Aug 30 2026)

- `PID 58151` at 248% CPU, 4.5GB RAM
- Running `qwen2.5:7b` for dealsdesk profile
- Started Aug 30 12:33
- **Pattern:** Not the qwen3:8b anythingllm uses (different process) — this is dealsdesk's per-profile Ollama instance
- Per Penny 2 directive, don't restart — but flag the load and let Brian decide

## 10. Empty `scraper_heartbeats` table

`scraper_heartbeats` table has 0 rows in 24h (verified Aug 30 15:43). Cross-agent heartbeats are not being written. This is a monitoring gap — agents that should be writing heartbeats aren't, so we can't see if they're actually running. Separate investigation needed.

Schema reminder: column is `scraper_id` / `scraper_type` / `status` / `tasks_completed` / `blocks_hit` / `last_task_at` / `reported_at` (not `last_run` / `scraper_name`).

## Template: Skip-the-Discovery Shortcut

When the :30 cron fires and you don't want to rediscover all of the above, run this exact sequence:

```bash
# 1. Outbox 24h by agent (DOESN'T use aliases in ORDER BY)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT agent, COUNT(*) as n, MAX(created_at) as last FROM successbrian_outbox \
   WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY agent ORDER BY COUNT(*) DESC;"

# 2. DealsDesk listings today
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT deal_tier, COUNT(*) as n FROM marketplace_listings \
   WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY deal_tier;"

# 3. DealsDesk rate-limit state
journalctl -u dealsdesk-agent --since "30 min ago" --no-pager 2>/dev/null | grep -E "Rate limited|New:" | tail -3

# 4. AnythingLLM API state
curl -s -m 5 http://127.0.0.1:3000/api/v1/health 2>/dev/null | head -c 50
# If starts with "<!DOCTYPE" → API broken, don't waste more calls

# 5. successbrian-svc delivery
journalctl -u successbrian-svc --since "5 minutes ago" --no-pager 2>/dev/null | grep -E "Delivered|Sent" | tail -3

# 6. System load
ps aux --sort=-%cpu | grep -E "llama-server|ollama" | grep -v grep | head -3
```

If 1, 2, 3 return sensible numbers, 4 returns "AnythingLLM: 200" (JSON, not HTML), and 5 shows recent deliveries, the system is healthy and the only P2-worthy content is throughput numbers.

## Key insight for future sessions

**The :30 cron prompt is WRONG about:**
- Table location (`leads_db` → `ecosystem_central`)
- Column names (`text` → `message_text`, `from` → `agent`)
- Existence of columns (`sent_at` doesn't exist, `status` doesn't exist)
- The agent name to use for Meghan (`meghan` → `meghan-alpha`)
- What "eBay finds" means (outbox → `marketplace_listings`)
- What "AnythingLLM API" means (returns JSON → returns HTML in this state)

Treat the cron prompt as a starting point, not a specification. The verified queries in `cron-30-analysis-queries.md` and this file are the source of truth.
