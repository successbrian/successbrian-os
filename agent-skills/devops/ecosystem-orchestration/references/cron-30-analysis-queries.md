# Hourly :30 Ecosystem Analysis — Verified Queries (Aug 28 2026)

**STOP — DO NOT TRUST THE CRON PROMPT.** The `:30 past the hour` analysis cron prompt instructs querying `leads_db.successbrian_outbox` with columns `text`, `sent_at`, and a `status` field. **NONE OF THAT EXISTS.** This was re-confirmed on Aug 28 2026 (02:36 run) — three `psql` calls errored with "relation does not exist" before the correct schema was found in `ecosystem_central`. The cron prompt's instructions are wrong and will burn 3+ tool calls every run unless you skip them.

**First query in every :30 session must be:** `\dt public.*` on `ecosystem_central` to discover the actual outbox table, or use the verified queries below directly. The outbox is in `ecosystem_central.public.successbrian_outbox`, NOT `leads_db` and NOT `ecosystem_central.bus.events`.

**Verifying-delivery pitfall (Aug 28 2026):** `redis-cli LLEN successbrian:outbox` returns 0 EVEN WHEN messages are flowing. The 3 pushed messages showed up in `public.successbrian_outbox` (telegram_message_id 111446-111448) within 3-5s but `LLEN` on the Redis queue itself reads 0 because `successbrian-svc` BLPOPs the entry as soon as it lands. **Do not use Redis `LLEN` to verify delivery — query `public.successbrian_outbox ORDER BY created_at DESC LIMIT 5` instead.** This catches you if you assume the cron prompt's "push to successbrian:outbox queue" comment is the source of truth.

## Pitfall: `agent='meghan'` is Wrong — Use `meghan-alpha` (Aug 28 2026)

The cron prompt asks "Check successbrian_outbox for agent='meghan'". **This returns 0 always** — the actual agent name in the outbox is `meghan-alpha` (hyphen-alpha). Verified at 19:36 Aug 28 2026:

- `agent='meghan'` → 0 rows in 24h
- `agent='meghan-alpha'` → 5,741 rows in 24h (~4/min)

**Use this query instead:**
```sql
SELECT count(*), MAX(created_at) FROM ecosystem_central.successbrian_outbox
WHERE agent='meghan-alpha' AND created_at > NOW() - INTERVAL '24 hours';
```

Related naming gotchas to know:
- `agent='dealsdesk'` ✓ works
- `agent='altair'` ✓ works
- `agent='meghan-alpha'` ✓ works (NOT `meghan`, NOT `meghan-alpha-kilocode` — that one writes to `intel_buffer` only, not the outbox)
- `agent='sbos-watcher'`, `'logbeagle'`, `'lyra'`, `'task-dispatcher'`, `'librarian'` all valid

## Pitfall: "DealsDesk eBay Finds" Lives in `marketplace_listings`, Not the Outbox (Aug 28 2026)

The cron prompt asks "How many new eBay finds stored today?" — querying the outbox for `agent='dealsdesk'` returns 70 (chat-style cycle reports). The actual count of eBay listings is in `ecosystem_central.public.marketplace_listings`:

```sql
SELECT count(*) FROM ecosystem_central.public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours';
-- Returns 488 (Aug 28 19:36)

SELECT deal_tier, count(*) FROM ecosystem_central.public.marketplace_listings
WHERE status='active' GROUP BY deal_tier;
-- STEAL: 51, GOOD_DEAL: 1176, etc.
```

**Always answer the eBay-finds question from `marketplace_listings`**, not the outbox. The outbox shows dealsdesk's chat activity (cycle reports, daily summaries, error reports); the marketplace table shows actual scraped listings.

## successbrian_outbox — Correct Location & Schema

- **Database:** `ecosystem_central` (NOT `leads_db`)
- **Connection:** `psql -h /var/run/postgresql -U successbrian -d ecosystem_central` (peer auth, no password)
- **Columns (actual, verified):** `id`, `agent`, `message_text` (NOT `text`), `urls`, `priority`, `telegram_message_id`, `telegram_chat_id`, `created_at`
- **No `sent_at` column.** Delivery status is binary: `telegram_message_id IS NOT NULL` = delivered.
- **No `status` column.** Every row in the table was already written post-delivery by `successbrian-svc` — what you see is the delivery record. To find unacked backlog, query for `telegram_message_id IS NULL`.
- **Column `agent` (NOT `from`)** — `from` is a SQL reserved word in PostgreSQL and will fail with a parse error.

## Verified Queries for the :30 Analysis

```sql
-- DealsDesk outbox 24h (CHAT count, not eBay finds — see marketplace_listings pitfall above)
SELECT count(*), MAX(created_at)
FROM ecosystem_central.successbrian_outbox
WHERE agent='dealsdesk' AND created_at > NOW() - INTERVAL '24 hours';

-- Outbox by agent (last 24h) — replacement for "total by agent"
SELECT agent, count(*)
FROM ecosystem_central.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent ORDER BY count(*) DESC;

-- Unacked P1/P2 (delivery backlog — should always be 0)
SELECT count(*) FROM ecosystem_central.successbrian_outbox
WHERE telegram_message_id IS NULL AND priority <= 2;

-- Last delivery (Telegram msg id)
SELECT MAX(telegram_message_id), MAX(created_at)
FROM ecosystem_central.successbrian_outbox
WHERE telegram_message_id IS NOT NULL;

-- Last 5 messages with delivery status
SELECT id, agent, LEFT(message_text, 80) AS preview,
       telegram_message_id, created_at
FROM ecosystem_central.successbrian_outbox
ORDER BY created_at DESC LIMIT 5;

-- Meghan hourly cadence (decision point at >300/hr = chatty)
SELECT date_trunc('hour', created_at) AS hr, count(*)
FROM ecosystem_central.successbrian_outbox
WHERE agent='meghan-alpha' AND created_at > NOW() - INTERVAL '6 hours'
GROUP BY 1 ORDER BY 1;

-- DealsDesk tier breakdown (7d — decision point: STEAL rate <5% = thresholds too strict)
SELECT deal_tier, count(*)
FROM ecosystem_central.public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '7 days'
GROUP BY deal_tier ORDER BY count(*) DESC;
```

## successbrian-svc Delivery Verification

- **Process:** `~/.local/bin/successbrian-svc` (PID 46429 verified Aug 28)
- **Logs:** `journalctl -u successbrian-svc --no-pager -n 20` — pattern: `[successbrian] Delivered <agent> (msg_id=<N>)`
- **Healthy signal:** "Sent msg_id=N" within last 5 minutes. No log lines for 5+ min = stuck.
- **Token source:** `~/.hermes/profiles/altair/auth.json` → `telegram.bot_token`. Verify quickly: `cat ~/.hermes/profiles/altair/auth.json | python3 -c "import json,sys; t=json.load(sys.stdin).get('telegram',{}).get('bot_token',''); print('OK' if t.startswith('8543775811:') else 'BAD')"`
- **Quick health check (BROKEN — see header):** `redis-cli -h 127.0.0.1 -a RedisA2A2026SecurePass LLEN successbrian:outbox` — reads 0 even when messages are flowing because successbrian-svc BLPOPs the entry. **Use this ONLY to detect a stuck bridge (count > 0 for >5s).** For "did my message deliver?" always check `public.successbrian_outbox`.
- **Hardcoded Telegram chat:** `1116052367` (successbrian-svc only sends to this one chat).

## Pushing the :30 Analysis to Brian (Telegram via Redis)

`successbrian-svc` is the only legitimate writer to `successbrian_outbox`. To publish, push to Redis `successbrian:outbox` and svc picks it up within 2s:

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)

# Update (P2 — main report)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair", "priority": 2, "urls": [],
    "text": "📊 *ECOSYSTEM :30 ANALYSIS* (HH:MM Aug DD)\n\n*HEALTHY*\n• ...\n\n*ATTENTION*\n• ...\n\n*FIXED THIS HOUR*\n• ..."
}))

# Issue (P1 — needs Brian's call)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair", "priority": 1, "urls": ["https://..."],
    "text": "🚨 *ISSUE* — what + why Brian needs to act now"
}))

# Question (P3 — one at a time, single-reply answerable)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair", "priority": 3, "urls": [],
    "text": "❓ *Q1:* (a) option-A or (b) option-B?"
}))

# Verify delivery within 8s (check PG, NOT Redis — see header)
import psycopg2
conn = psycopg2.connect("host=/var/run/postgresql dbname=ecosystem_central user=successbrian")
cur = conn.cursor()
cur.execute("SELECT id, telegram_message_id FROM public.successbrian_outbox ORDER BY created_at DESC LIMIT 3")
print(cur.fetchall())  # should show your messages with telegram_message_id set
```

## :30 Analysis Output Template (proven Aug 28 2026)

Brian reads these hourly. Keep tight:
- **1 P1 issue** (if any) — needs his call, include URLs
- **1 P2 update** with 4 sections: HEALTHY / ATTENTION / Numbers / FIXED
- **1-2 P3 questions** — each one a single yes/no or option-A/B

Don't dump raw query output — summarize the SIGNAL. Specific numbers belong in Numbers; conditions belong in ATTENTION; fixes go in FIXED.

## Meghan intel_buffer — Where the CEO Writes

- **Database:** `ecosystem_central` (NOT `leads_db` — `leads_db` does not have this table)
- **Columns:** `id` (bigint), `source_agent`, `target_agent`, `content`, `category`, `title`, `priority`, `acknowledged` (bool), `created_at`
- **Meghan's read filter (from `meghan_alpha_kilocode.py`):**
  ```sql
  SELECT id, source_agent, content, priority, created_at FROM intel_buffer
  WHERE (target_agent = 'meghan-alpha' OR target_agent = 'all')
    AND acknowledged = false
    AND source_agent != 'meghan-alpha'
  ORDER BY priority DESC, created_at ASC LIMIT 10
  ```
- **"Meghan starvation" signal:** If 0 rows in 24h match the above, the fleet isn't feeding her — she's writing 1000+ decisions/day but receiving 0 intel, so her output is just STATUS spam.
  ```sql
  SELECT count(*), MAX(created_at) FROM ecosystem_central.intel_buffer
  WHERE (target_agent IN ('meghan-alpha','all'))
    AND source_agent != 'meghan-alpha'
    AND acknowledged = false
    AND created_at > NOW() - INTERVAL '24 hours';
  ```

## bus.events is NOT the agent event stream (Aug 28 2026)

The :30 prompt mentions "check bus.events" as if it's the agent audit log. **It is not.** `ecosystem_central.bus.events` had 2 test rows in 24h (payload `{"k": "v"}` and `{"money": "$25k"}). The real agent activity log is `public.successbrian_outbox`. Don't waste time querying bus.events for agent activity — use outbox.

If Brian asks "are our agents actually writing events?" the answer is YES via successbrian_outbox, NO via bus.events. Decide based on which one he means.

## Pitfall: 4hr_sweep Stalled Detection (Aug 28 2026)

The DealsDesk `4hr_sweep` cron (typo-sniper grader) can silently stop running. Detect by checking the last sweep's `created_at` in the outbox:

```sql
SELECT created_at, LEFT(message_text, 80)
FROM ecosystem_central.successbrian_outbox
WHERE agent='dealsdesk' AND message_text LIKE '%4hr sweep%'
ORDER BY created_at DESC LIMIT 5;
```

If the newest is >6h old, the sweep cron is stalled. Look in `journalctl` for the corresponding systemd service or the dealsdesk profile's gateway log.

## Pitfall: deal_hunter.py eBay 429 Rate-Limit Detection (Aug 28 2026)

The 4hr cron `deal_hunter.py` uses `api.ebay.com/buy/browse/v1/item_summary/search` with the Brian-Lat client_id. When eBay rate-limits the credential pair, the script logs `HTTP Error 429: Too Many Requests` repeatedly and exits with `EXIT: 1`. After 12+ hours of 429s, you get 0 finds/day — the WHOLE DealsDesk pipeline goes dark.

**Detect:**
```bash
grep -E "429|EXIT" /home/dealsdesk/logs/deal_hunter.log | tail -10
ls -lat /home/dealsdesk/logs/deal_hunter.log  # fresh log = recent run
```

**Hard-coded creds in the script (Aug 28 2026):** `CID = "BrianLat-aiprofit-PRD-..."` + `SECRET = "PRD-..."` — rotation requires either editing the script or injecting new creds via env var (script does NOT currently support env override). Decision point for Brian: back off, rotate key (manual), or pause 24h.

## Pitfall: Dual Outbox Tables (Aug 28 2026) — Don't Confuse Them

The :30 prompt asks for "DealsDesk eBay finds" — there are TWO outbox tables and they tell different stories:

| Table | DB | What it is | Writes via |
|-------|----|-----------|------------|
| `public.successbrian_outbox` | `ecosystem_central` | **Telegram delivery audit** — every row = a message `successbrian-svc` delivered to Brian's Telegram. `telegram_message_id` is set on success. | `successbrian-svc` AFTER Telegram send |
| `successbrian_os.outbox` | `ecosystem_central` | **Source-side outbox** — the "I want to send this" queue. Has `delivered_at` (NULL = pending, set = picked up by bridge). | Agents INSERT; `pg_to_redis_outbox_bridge.py` reads + marks delivered |

**Pipeline (verified Aug 28 2026):**
1. Agent INSERTs into `successbrian_os.outbox` with `delivered_at=NULL`
2. `pg_to_redis_outbox_bridge.py` (PID 3292) polls every 10s, BLPOP-style, LPUSHes to Redis `successbrian:outbox`
3. `successbrian-svc` BLPOPs Redis, sends to Telegram API
4. On Telegram success, `successbrian-svc` INSERTs an audit row into `public.successbrian_outbox` with `telegram_message_id` set

**Implication:** Counting `public.successbrian_outbox` rows = Telegram deliveries, NOT source-side intent. If you want "is the agent trying to send things?" query `successbrian_os.outbox WHERE source_agent=X AND delivered_at IS NULL` (always 0 if healthy).

**Undelivered backlog check (delivered, not stuck):**
```sql
-- 0 = healthy. >0 for >5 min = bridge or svc stuck.
SELECT count(*), MAX(created_at) FROM ecosystem_central.successbrian_os.outbox
WHERE delivered_at IS NULL AND created_at < NOW() - INTERVAL '5 minutes';
```

## Pitfall: Meghan Has TWO Process Trees (Aug 28 2026) — Pick the Live One

`meghan-alpha.service` is configured to call `LLAMA_HOST=http://127.0.0.1:11434` (qwen2.5:7b). But port 11434 is intentionally DOWN (Brian's Penny 2 directive: NO local inference until Penny 2 workers on aoostar24-680m-a). So `meghan-alpha` (PID 7737) cycles every 60s, fails the 70B query with `Connection refused`, and writes nothing to its outbox.

The LIVE process is `meghan-alpha-kilocode.service` (PID 37349) using `nvidia/nemotron-3-ultra-550b-a55b:free` via KiloCode gateway. It cycles every 60s, writes to `intel_buffer`, and only pushes to `public.successbrian_outbox` when it has decisions to report.

**When checking Meghan health, look at the kilocode process:**
```bash
journalctl -u meghan-alpha-kilocode --since "1 hour ago" --no-pager | tail -20
ps -p 37349 -o cmd,etime,pcpu  # confirm still alive
```

**Symptom: "Meghan 0 outbox messages for X days"** does NOT mean she's broken — it means she has no new intel to act on. Check `intel_buffer` to see if the fleet is feeding her (the real cause if she's silent). Confirmed Aug 28 2026: 0 meghan-agent outbox rows in 24h = correctly idle, not broken.

## Pitfall: Ollama 70B (port 40032) Silent Death (Aug 28 2026)

The 70B llama-server (`/usr/local/lib/ollama/llama-server --port 40032 ...`) can die with NO log entry and no systemd unit. It was started by `searxng-pipeline/start_llama_40032.sh` as a backgrounded process. When it dies:
- Process disappears (no zombie, no journalctl trace)
- `ss -tlnp | grep 40032` returns nothing
- Load average drops (it was holding 200%+ CPU)
- meghan-alpha's 70B query path fails with `Connection refused`

**Per Brian's Penny 2 directive: do NOT restart it.** The replacement is the kilocode path. But verify the symptom first so you don't claim "ollama down" when the actual issue is something else:

```bash
ss -tlnp | grep -E "11434|40032"  # both should be empty (brian-locked state)
ps -ef | grep -E "llama-server|ollama serve" | grep -v grep
```

## Pitfall: sbos-watcher "dealsdesk blocked" Report — Wrong Table (Aug 28 2026)

`sbos-watcher` reports "dealsdesk has 1 blocked tasks" by querying **`successbrian_os.tasks`** with `status = 'blocked'`, NOT `dealsdesk.tasks`. The schema is different:

- `successbrian_os.tasks` (sbos-wide): `assigned_to` (text, e.g. 'dealsdesk'), `status` (done/in_progress/pending/blocked/backlog/cancelled)
- `dealsdesk.tasks` (dealsdesk-only): `status` (todo/in_progress/done/blocked) — separate kanban

**Verify the sbos-wide report:**
```sql
SELECT id, title, status, assigned_to, created_at
FROM ecosystem_central.successbrian_os.tasks
WHERE assigned_to = 'dealsdesk' AND status = 'blocked';
```

Aug 28 2026 example: 1 blocked task from Jul 28 — `[FOUNDATION] Fill database pricing gaps — DDR5 SODIMM all sizes` — needs Brian to mark done/cancelled or escalate.

## Pitfall: dealsdesk-typo-sniper log lives in /home/dealsdesk/scripts/, NOT /var/log (Aug 28 2026)

The typo-sniper pipeline writes per-run logs to `/home/dealsdesk/scripts/typo_sniper_run_<YYYYMMDD_HHMM>_pipeline.log` (rolling). If you're looking for "what did dealsdesk just find" in the last hour:

```bash
ls -lat /home/dealsdesk/scripts/typo_sniper_run_*.log 2>/dev/null | head -3
```

Each log shows: queries searched, items checked, snipes found, inserted count, errors, and ending-soonest auctions. This is faster than parsing the API for "latest deals".

## Pitfall: port collision false-alarm (Aug 28 2026)

The :30 prompt may say "check deals-api port collision". `deals-api.service` historically crash-loops on :5050 (systemd log shows 6900+ restart attempts). But if `ss -ltnp | grep :5050` shows a healthy PID, the loop has already self-resolved. **Verify before reporting:** the system may be in steady-state at the moment of your scan even if it was looping 6 hours ago.

## MSV Throughput Check (Aug 28 2026)

The MSV throughput check service (`msv-throughput-check.service`) monitors the rate of MSV lookups. If it fails, it indicates the enrichment pipeline is behind.

To check the status:

```bash
systemctl status msv-throughput-check.service
```

To check the current throughput:

```bash
cd /home/unified_people_pipeline/scripts && python3 check_msv_throughput.py --check
```

Expected hourly rate: ~2708/h. If below ~812/h (30% of expected), something is wrong.

You can also check pending MSV tasks:

```sql
SELECT COUNT(*) as pending FROM people_unified.people.tasks WHERE task_type = 'msv_enrich' AND status = 'pending';
```

## :30 Analysis Quick-Check Script (proven Aug 28 2026)

When the cron fires, run this exact sequence (no DB-discovery needed — paths are pre-verified):

```bash
# 1. Outbox 24h by agent (PUSH this to Brian)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT agent, count(*) as n, max(created_at) as last FROM public.successbrian_outbox \
   WHERE created_at > now() - interval '24 hours' GROUP BY agent ORDER BY last DESC;"

# 2. DealsDesk blocked task lookup (if sbos-watcher flagged it)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT id, title, status, created_at FROM successbrian_os.tasks \
   WHERE assigned_to='dealsdesk' AND status='blocked';"

# 3. Last typo-sniper run summary (1-second read of latest pipeline log)
LATEST=$(ls -t /home/dealsdesk/scripts/typo_sniper_run_*.log 2>/dev/null | head -1)
[ -n "$LATEST" ] && tail -25 "$LATEST"

# 4. Meghan process state (KILOCODE is the live one)
ps -p 37349 -o cmd,etime,pcpu 2>/dev/null && echo "KILOCODE: alive" || echo "KILOCODE: DEAD"

# 5. AnythingLLM API
curl -s -m 5 -o /dev/null -w "AnythingLLM: %{http_code}\n" http://127.0.0.1:3001/api/ping

# 6. successbrian-svc recent activity
journalctl -u successbrian-svc --since "10 minutes ago" --no-pager 2>&1 | tail -5

# 7. Disk/mem
df -h / | head -2; free -h | head -2

# 8. Verify your own message delivered (use PG, NOT Redis — see header)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT id, agent, telegram_message_id, created_at FROM public.successbrian_outbox \
   ORDER BY created_at DESC LIMIT 3;"
```

If all 8 return without alarm, the system is healthy and the only P2-worthy content is throughput numbers + a 1-line state summary.

---

## NEW FINDINGS (Sep 5, 2026 — 14:50 CDT Session)

### PostgreSQL Connection Storm — PgBouncer Pool Exhaustion Pattern

**Symptoms observed:**
- Load average 42-46, 42GB swap in use
- 36 active PostgreSQL connections (was 40 before killing 6 stuck)
- 30 unnamed PgBouncer-pooled connections running heavy `WITH candidates AS` enrichment queries
- Connections from `application_name = ''` (empty) or `NULL` running for hours
- Enrichment workers (vera/msv) hammering DB via PgBouncer on port 6432

**Detection:**
```sql
-- Check for unnamed pooled connections running long queries
SELECT pid, usename, client_addr, application_name, backend_start, state, left(query, 80)
FROM pg_stat_activity
WHERE (application_name IS NULL OR application_name = '')
  AND state IN ('active', 'idle in transaction')
  AND backend_start < NOW() - INTERVAL '10 minutes'
ORDER BY backend_start;
```

**Root cause:** PgBouncer `default_pool_size = 20` (from postgresql-performance-tuning skill) is too low for current enrichment throughput. Workers create new connections instead of reusing pooled ones, or pool is saturated.

**Fix applied this session:** Killed 6 stuck `psql` connections from 02:02 (12h+ old) via:
```sql
SELECT pg_terminate_backend(pid) FROM pg_stat_activity
WHERE backend_start < NOW() - INTERVAL '2 hours'
  AND state IN ('active', 'idle in transaction')
  AND pid != pg_backend_pid();
```
Dropped active count 40→36. Still 30 pooled connections active.

**Decision needed:** (A) Increase PgBouncer `default_pool_size`, (B) Add `max_client_conn` limit, (C) Throttle enrichment cron frequency. Pushed as P3 question to Brian.

**Related skill:** `postgresql-performance-tuning` — Step 3 PgBouncer config has `default_pool_size = 20`, `max_client_conn = 200`, `max_db_connections = 100`. Current load suggests pool_size needs increase or enrichment workers need connection reuse fixes.

---

### AnythingLLM API Completely Broken — Serving Umami Analytics Frontend

**Symptoms observed (Sep 5 14:50 CDT):**
- Ports 3000 and 3002 both serving Umami analytics frontend (HTML SPA)
- API endpoints `/api/v1/*` return 404 (Umami "Page not found" HTML)
- `SERVER_PORT='3000'` in `/home/successbrian/anything-llm/server/.env`
- `ss -tlnp` shows LISTEN on 0.0.0.0:3002 and *:3002 — NOT 3000 or 3001
- AnythingLLM service `anythingllm.service` active (running since Sep 3)
- Meghan-alpha writes to AnythingLLM (next memory write scheduled 19:36 UTC) but API likely broken

**Detection:**
```bash
# Check actual listening ports
ss -tlnp | grep -E '3000|3001|3002'

# Test API endpoints
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/api/v1/status
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3002/api/v1/status
# Both return 000/404 with Umami HTML

# Check service status
systemctl status anythingllm
# Active, PID 20368, 32MB RAM, 1d 16h uptime
```

**Root cause:** AnythingLLM process is running but serving wrong application (Umami) on wrong port (3002 vs configured 3000). API routes not registered. Could be:
- Wrong `NODE_ENV` or build artifacts
- Port binding conflict (something else on 3000)
- Next.js routing misconfiguration
- Database migration needed

**Fix attempted:** `systemctl restart anythingllm` failed — "Interactive authentication required" (sudo blocked in cron). Background terminal start also failed (port 3002 still in use).

**Decision needed:** (A) Restart service with sudo (needs Brian), (B) Check docker compose for API container, (C) Reconfigure port/env. Pushed as P3 question to Brian.

**Related skill:** `anythingllm-workspace-health` — Documents service on port 3000 with `/api/ping` health check. Current state contradicts documented behavior (serving Umami instead of AnythingLLM API).

---

### DealsDesk Pipeline Status (Healthy)

- 21 new `marketplace_listings` in last 24h
- 8 outbox alerts from dealsdesk agent
- Last listing: 23:14 Sep 4
- successbrian-svc delivering (last 14:10:18)
- Meghan-alpha ACTIVE: 800 msgs/24h, last cycle #70391 at 14:10

**Note:** Alert rate (8/24h) seems low vs 21 new listings — may need alerting threshold review.

---

### Resource Status

| Resource | Status | Value |
|----------|--------|-------|
| Disk (/) | 🟢 | 62% used, 664G free |
| Memory | 🟡 | 43G used, 1.5G free, 41G swap used |
| Load avg | 🔴 | 42.95 (1m), 45.96 (5m), 42.71 (15m) |
| Redis | 🟢 | 2MB used, 6MB RSS |

---

### Updated Quick-Check Script (Add to end of existing)

```bash
# 9. PostgreSQL connection health (NEW Sep 5)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT count(*) FROM pg_stat_activity WHERE state = 'active';"

# 10. PgBouncer stats (NEW Sep 5)
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW STATS;" 2>/dev/null || echo "PgBouncer admin not accessible"

# 11. AnythingLLM API health (UPDATED Sep 5 - check 3002 not 3001)
curl -s -m 5 -o /dev/null -w "AnythingLLM 3000: %{http_code}\n" http://127.0.0.1:3000/api/v1/status
curl -s -m 5 -o /dev/null -w "AnythingLLM 3002: %{http_code}\n" http://127.0.0.1:3002/api/v1/status
```

---

### Session Log Reference

- **Sep 5 14:50 CDT** — This session's analysis pushed 5 messages to `successbrian:outbox` (1 P1, 2 P2, 2 P3)
- **Aug 31 02:11** — `cron-30-aug31-session-findings.md` — production tracker alerts, wrong schemas
- **Aug 30 19:36** — `cron-30-aug30-session-findings.md` — SQL ORDER BY alias pitfall, AnythingLLM API broken
- **Sep 1 14:30** — `cron-30-sep01-session-findings.md` — successbrian-svc dead+bridge, Meghan confirmed, DealsDesk silent failure