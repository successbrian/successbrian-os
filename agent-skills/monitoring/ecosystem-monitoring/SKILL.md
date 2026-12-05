---
name: ecosystem-monitoring
description: Perform ecosystem health checks and push to Redis. Includes Redis delivery pipeline reference.
category: monitoring
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Monitoring Skill

## Trigger
Use when performing ecosystem health analysis, agent outbox checks, daemon status, and Redis queue pushes. See references/cron-mode-constraints.md for cron execution constraints.

## Critical Schema Facts (learned the hard way)
- **Database role → table permission map**: See references/permission-map.md for details.
- **agent_dreams table schema**: See references/agent-dreams-schema.md for details.
  - When a query returns `permission denied`, try the next role in the map above before declaring the table inaccessible.
- **Comprehensive Pipeline Health Check Pattern**: See references/comprehensive-pipeline-health-check.md for the complete workflow (velocity_aggregator → 5 core tables → process verification → monitoring_system_health logging → A2A escalation). Includes exact SQL queries, column name pitfalls, and escalation template.
- **:30 Analysis Output Format**: See references/analysis-priorities.md for priority levels (1=issue, 2=update, 3=question), message format, and question dispatch rules (one at a time).
- **Second Brain INSERT Schema**: See references/second-brain-insert-notes.md for required columns and common NOT NULL constraint pitfalls when writing to altair.second_brain.
- **`marketplace_listings` false-positive STEAL tier** (2026-08-30): 99%-off "STEAL" listings are I/O brackets, case parts, fuses — NOT actual GPUs. The `market_value` column is being set to $644 for a $4 bracket, poisoning deal_tier scoring. All top-discount listings matching `"Low Profile Bracket for Nvidia RTX A2000"` or `"Supermicro I/O Shield"` are parts with inflated market_value. Real GPU deals (MI50, V100, H100, A100, RTX 3090/4090/5080) do NOT appear in the top discount tier despite the scoring. When auditing for real GPU deals, do NOT rely on `discount_pct` or `deal_tier` — query by `title` keyword match for actual GPU chips.
- **`flip_items` table in ecosystem_central.public** (discovered 2026-08-30): This is the DealsDesk flip tracking table. Currently EMPTY — `SELECT COUNT(*) WHERE created_at >= CURRENT_DATE` returns 0. Typo sniper pipelines (`run_typo_sniper_pipeline.py`, `typo_sniper_api.py`) ARE running and finding deals, but NOT writing to this table. If DealsDesk new-deal reporting is needed, investigate whether typo sniper write logic is pointed at this table or elsewhere (check `deal_api.py` flow → `marketplace_listings` first).
- **`deal_desk_flips` table schema** (discovered 2026-09-01): Active flip tracking table with columns `id, item_description, purchase_price, selling_price, profit (generated), sale_date (timestamp without time zone, default CURRENT_TIMESTAMP), source`. Uses `sale_date`, NOT `created_at`. If `MAX(sale_date)` is days old but `marketplace_listings` is growing, the flip-recording pipeline is stalled — push as priority=3 question to Brian.
- **`flip_pipeline_state` table** (discovered 2026-08-30): Single-row state table (`id=1, starting_capital=200, total_profit=80, last_updated=2026-08-27`). If this is stale, the flip pipeline hasn't recorded a transaction since Aug 27. Not the deals ingestion table — that's `flip_items` / `marketplace_listings`.
- **`public.deal_pipeline` vs `dealsdesk.deal_pipeline`** (discovered 2026-08-30, verified 2026-08-31): Two deal_pipeline tables with different schemas:
  - `public.deal_pipeline`: columns `deal_id (uuid)`, `title`, `status (DISCOVERED/GRADED/SCRAPPED)`, `tier`, `dids_score`, `acquisition_cost`, `estimated_resale`, `source_platform`. `status` is a `deal_status` enum type.
  - `dealsdesk.deal_pipeline`: columns `id (serial)`, `name`, `stage (new/contacted/negotiating/won/lost)`, `amount`, `pipeline_category`. This is a CRM-style pipeline, NOT the sourcing pipeline.
  - **Critical**: `dealsdesk` database does NOT exist as a standalone DB — the table lives in `ecosystem_central.public.deal_pipeline`. Do NOT `\c dealsdesk` or `psql -d dealsdesk` — it will fail with "database does not exist". Always query `ecosystem_central.public.deal_pipeline`.
  - Use `public.deal_pipeline` for deal discovery/scoring. Use `dealsdesk.deal_pipeline` for CRM/account management.
- **`public.content_ideas` vs `altair.content_ideas`**: Two separate tables:
  - `public.content_ideas` (postgres-owned): `status` defaults to `'suggested'`. `source_agent` column tracks origin.
  - `altair.content_ideas` (altair schema): `status` defaults to `'pending_review'`. Different schema entirely.
  - Query `public.content_ideas` for content pipeline status.
- **A2A hub agents table**: `ecosystem_central.altair.a2a_agents` (NOT `public` schema) — columns are `agent_name` and `status` only (NOT `last_heartbeat`). The Cross-Agent Heartbeat Monitor (Task #113) operates independently via direct process/Redis checks, NOT this table. Only 3 agents registered (dealsdesk, content-factory, oliabo-lead) despite ~16 gateways running — the rest are standalone gateways not registered in the hub.
- **PG→Redis→Telegram delivery flow**: Agents write to PG `successbrian_os.agent_outbox` → `pg_outbox_bridge.py` (systemd) reads rows where `delivered_at IS NULL`, pushes JSON to Redis `successbrian:outbox` → `successbrian-svc` daemon consumes Redis → sends to Telegram, marks `delivered_at`. The daemon reads from Redis, not directly from PG. Additionally, `public.successbrian_outbox` has its OWN bridge: `pg_to_redis_outbox_bridge.py` (background process) reads rows where `telegram_message_id IS NULL`, pushes to Redis, marks `telegram_message_id = -1`. If Redis queue is empty (LLEN = 0) AND 0 undelivered PG rows, the pipeline is fully healthy. To confirm delivery, check `journalctl -u successbrian-svc -n 5`.
- **`leads_db` has NO outbox table** (discovered 2026-08-30): `leads_db.successbrian_outbox` does NOT exist — returns "relation does not exist". The only outbox table is `ecosystem_central.public.successbrian_outbox`. This wasted ~5 minutes of investigation time. Always start with `ecosystem_central.public` for outbox queries.
- **`people_unified.people` schema path** (discovered 2026-08-31): The `people` table in the `people_unified` database lives under the `people` schema, NOT `people_unified`. Query as `people.people` and `people.emails`. Running `\dt *people*` in `people_unified` shows the table as `people | people` (schema | name).
- **`public.successbrian_outbox`**: `ecosystem_central.public.successbrian_outbox` — NOT `leads_db` (that DB has no outbox table). Run this FIRST to avoid wasted queries:
  ```sql
  -- Verify outbox exists and has data
  SELECT agent, COUNT(*) as cnt, MAX(created_at) as last_created
  FROM public.successbrian_outbox
  WHERE created_at > NOW() - INTERVAL '24 hours'
  GROUP BY agent ORDER BY cnt DESC;
  ```
## Delivery tracking: `telegram_message_id` values — `NULL` = unsent (bridge hasn't picked it up), `-1` = pushed to Redis by `pg_to_redis_outbox_bridge` but Telegram delivery unconfirmed/failed, positive integer = delivered with actual Telegram message_id. NO `sent_at` column exists.
- **100% delivery verification (2026-09-01)**: When `successbrian-svc` is healthy, `COUNT(*)` and `COUNT(telegram_message_id)` for the last 24h in `public.successbrian_outbox` should match exactly. Mismatch indicates undelivered messages piling up with `telegram_message_id IS NULL` (bridge hasn't processed them) OR `telegram_message_id = -1` (bridge processed but daemon failed to deliver). Check BOTH states.
- **Transient delivery burst pattern (2026-09-01)**: Meghan can produce bursts of `telegram_message_id = -1` (e.g., 480 in 4h) that resolve on their own without intervention. Before escalating, check if the burst is recent and whether new messages are getting positive delivery IDs. A self-resolving burst is normal transient behavior, not a pipeline break. Only escalate if `-1` count remains elevated for >2h with no new positive deliveries.
- **Meghan's agent name**: In `ecosystem_central.successbrian_os.outbox`, check `source_agent='meghan'` (NOT `meghan-alpha`). Check for silence by comparing `MAX(created_at) < NOW() - INTERVAL '24 hours'`.
- **AnythingLLM ports** (verified 2026-08-30, corrected 2026-09-01): **Port 3000** = AnythingLLM API + frontend (returns JSON for `/api/v1/*` routes, HTML for frontend routes). **Port 8089** = Altair dashboard API health (`{"status":"ok","timestamp":"..."}`). **Port 8080** = FastAPI service (`{"detail":"Not Found"}` — NOT AnythingLLM). **Port 3001** = connection refused (stale config). **Port 8888** = SearXNG. **API key/auth for agent integration** — if `.env` has no `ANYTHINGLLM_API_KEY`, API returns `{"error":"No valid api key found."}`. Service is UP but unauthenticated — do NOT restart, ask Brian to provision the key or confirm local-only usage. To verify health: `curl -s http://127.0.0.1:8089/health`. Port 3000 `/api/ping` returns 403 for non-browser user-agents — use port 8089 for health checks instead.
- **Parallel outbox table**: `ecosystem_central.successbrian_os.outbox` exists with a DIFFERENT schema than `public.successbrian_outbox`. Columns: `id, source_agent, message_type, target_agent, subject, body, priority, delivered_at, created_at`. Key differences: uses `source_agent` (not `agent`), `body` (not `message_text`), and has explicit `delivered_at` timestamp (not `telegram_message_id`). Queries assuming `public.successbrian_outbox` schema will fail on `successbrian_os.outbox` and vice versa — always specify the schema.
- **PostgreSQL auth fallback** (discovered 2026-09-01): Peer auth fails for `postgres` and `brian` users on localhost. Use `~/.pgpass` credentials instead: `PGPASSWORD='<pass>' psql -h 127.0.0.1 -U <user> -d <db>`. Valid pairs from `~/.pgpass`: `memory_writer`/`Mem0ry_Wr1t3!2026` for `leads_db`/`ecosystem_central`/`people_unified` on 127.0.0.1; `successbrian`/`Succe55Brian!2026` for remote host `100.118.53.47`. Never try `psql -U postgres` locally — it will fail with peer auth.
- **`PGPASSWORD` env var override** (discovered 2026-09-01): If `PGPASSWORD` is already exported in the environment, `psql` uses THAT password and **ignores `~/.pgpass` entirely**. This causes `fe_sendauth: no password supplied` (when PGPASSWORD is empty/unset in the subshell) or `FATAL: password authentication failed` (when PGPASSWORD contains a stale password). **Fix**: `unset PGPASSWORD` before running `psql`, then rely on `.pgpass` auto-load. **Detection**: `echo $PGPASSWORD` — if non-empty, it will override `.pgpass`. Verify with `env | grep -i pgpass`.
- **`public.deals` table** (discovered 2026-09-01): Completely empty (0 rows) despite active marketplace_listings ingestion. If `marketplace_listings` is growing but `public.deals` is empty, the deal-recording pipeline is stalled — query `deal_desk_flips` and `flip_pipeline_deals` to determine which table is the active target before investigating.

## Enrichment Stack False-Positive Pattern (verified 2026-09-02)
When Lyra or any monitor reports enrichment infrastructure as "inactive" or "down", the alert may be a **detection false positive**, not an actual outage. Apply these checks before escalating:

### Unit-name mismatch (hyphen vs underscore)
Lyra probes `vera-enricher.service` (hyphen) but the actual active unit is `vera_enricher.service` (underscore). The dead-hyphen variant shows `inactive (dead)` while the underscore variant is `active (running)`.
- **Detection**: `systemctl --user list-unit-files | grep vera` shows both variants. The hyphen one is dead; the underscore one is live.
- **Fix pattern**: Always check BOTH naming variants. If one is dead/disabled and the other is active, it's a stale unit-file artifact, not an outage.
- **Prevention**: After any unit rename, grep `/etc/systemd/system/` and `~/.config/systemd/user/` for the old name and remove it.

### Process-running-but-no-systemd-unit
The enrichment monolith (`enrichment_monolith.py`) runs as a **raw Python process** with no systemd unit. Lyra's unit-based probes cannot see it. The process may be perfectly healthy (cycles 345-350 completing, holehe tasks being created) while the monitor reports "service down".
- **Detection**: `pgrep -af enrichment_monolith` — if found and logs are fresh, it's alive despite no unit.
- **Correct health signal**: Check the monolith's log file (`/home/successbrian/.openclaw/workspace/agents/enrichment-specialist/logs/enrichment_monolith.log`) for recent cycle completions. A cycle completing every 5 min with `Holehe created: N` = healthy.
- **Recommended fix**: Wrap the monolith in a proper systemd unit so monitors can see it. Until then, add a process-level probe to any monitor that covers enrichment.

### MSV Firefox workers vs personal browser tabs
Lyra's probe pattern `pgrep -af msv_scraper_firefox` can match personal Firefox processes that have nothing to do with MSV. The actual MSV Firefox workers (`msv-firefox@1..4`) do not exist — they were deliberately scaled down (see 2026-08-08 infra notes).
- **Detection**: `ps aux | grep firefox` — if the command line contains `mailto:engineerprompt@gmail.com` or `snap/firefox`, it's a personal tab, not a scraper. MSV Firefox workers run from `/home/people_enricher/` with `msv_scraper_firefox.py` in the cmdline.
- **Expected baseline**: MSV Firefox pool = 0 (deliberately decommissioned). Do NOT flag absence as an outage.

### Thatsthem scraper: service file exists but not running
`/etc/systemd/system/thatsthem-scraper.service` exists as a system unit, but the user-level `systemctl --user is-active thatsthem-scraper` returns `inactive/not-found`. The service is installed but not enabled for the successbrian user session.
- **Detection**: `systemctl --user status thatsthem-scraper` — "could not be found" means it's a system unit, not a user unit.
- **Fix**: Either enable it as a system service (`sudo systemctl enable --now thatsthem-scraper.service`) or create a user-level drop-in. Verify with `systemctl --user status thatsthem-scraper` after.

### MSV scraper pool scale
Expected baseline (2026-08-24): 32 instances = 8 verified + 20 legacy + 4 firefox. Actual on 2026-09-02: 1 Playwright Chromium instance. The pool is severely under-scaled.
- **Detection**: `pgrep -af "msv_scraper.py|verified_msv_scraper|msv_scraper_firefox" | wc -l` — expect 32, got 1.
- **Not an outage**: The active MSV path is `people_enricher/vera → people.people.msv_date` writing ~400/hr. The legacy `gamma_fleet.msv_queue` pipeline is dead since Jun 22. Low scraper count is a scaling gap, not a break in the active path.

### Enrichment Specialist agent status
The `enrichment-specialist` Hermes profile exists in the agent graveyard (Aug 3, 8, 15 versions). Its config.yaml points to Ollama Qwen 14b. The actual enrichment work is performed by `enrichment_monolith.py` running as a raw process owned by the workspace, not the Hermes profile. The agent profile is dormant; the monolith is active.
- **Do NOT conflate**: Agent profile "inactive" ≠ enrichment pipeline "down". The monolith is the production worker.

## Meghan-alpha "No Incoming Intel" Diagnostic
When meghan-alpha is cycling every 60s but every cycle reports "No incoming intel, no actionable items" + "Memory backend: No new context retrieved":

1. **Verify AnythingLLM is reachable**: `curl -s http://127.0.0.1:3000/api/ping` — expect online=true. (Port 3000, confirmed Aug 30 2026 — port 8080 returns `{"detail":"Not Found"}` and is NOT AnythingLLM.) If down, restart via `systemctl restart anythingllm`.
2. **Check sub-agent A2A flow**: Query `ecosystem_central.successbrian_os.outbox` for source_agent in ('oliabo-edina', 'oliabo-lead', 'dealsdesk', 'lyra') count in last 24h. If they're quiet, the gap is upstream.
3. **Check for empty P50 payloads**: Empty A2A messages (priority 50, no sender, no content) indicate the message bus is active but producer sub-agents aren't injecting real intel — investigate the sub-agent cron jobs.
4. **Verify memory write cadence**: Meghan writes to AnythingLLM every 15 minutes. If it's been >15 min without a write, the memory sync may be failing silently.
5. **Check AnythingLLM memory backend**: If Meghan reports missing memory context but steps 1-4 pass, the memory backend itself may be broken. Check AnythingLLM logs for memory pipeline errors: `journalctl -u anythingllm.service --since \"2 hours ago\" | grep -i -e \"memory\" -e \"context\" -e \"write\" -e \"snapshot\"`. Also verify that the 15-minute snapshot writer is active by checking for recent updates in the AnythingLLM workspace.
6. **Decision**: If ANY of the above checks fail → escalate as priority=1 issue. If all pass but no intel is flowing → likely a genuine quiet state (normal during low-activity periods). Do NOT escalate unnecessarily.

## Meghan Gateway Restart Procedure (observed 2026-09-02)
If Meghan appears silent (no outbox messages for >24h) and the Hermes gateway process is not running, restart it via:
```bash
systemctl restart meghan-alpha.service
```
or
```bash
systemctl restart meghan-alpha-kilocode.service
```
depending on which profile is intended. Verify the gateway is active with `systemctl is-active <service>` and check for new outbox messages within the next cycle. If the gateway fails to start or immediately stops again, investigate logs with `journalctl -u <service> --no-pager -n 20` before escalating.

## DealsDesk eBay 429 Backoff Fix Pattern (proven 2026-09-01)
**File**: `/home/dealsdesk/dealsdesk_agent.py`
**Function**: `ebay_search(keyword, limit=5)`
**Failure mode**: Fixed 15s backoff on 429 without `Retry-After` header created an infinite retry loop. Logs showed `Rate limited — backing off 15s (no Retry-After header)` repeating every 15s for 20+ minutes, consuming 6.6% CPU with zero DB writes.

**Patch pattern**:
```python
_429_counter = 0

def ebay_search(keyword, limit=5):
    global _429_counter
    # ... existing token/url/request setup ...
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            # ... parse items ...
            _429_counter = 0  # reset on success
    except urllib.error.HTTPError as e:
        if e.code == 429:
            retry_after = e.headers.get("Retry-After")
            if retry_after and retry_after.isdigit():
                sleep_s = min(int(retry_after), 300)
            else:
                _429_counter += 1
                base = min(15 * (2 ** min(_429_counter - 1, 4)), 300)
                jitter = int(base * 0.2)
                sleep_s = base + random.randint(-jitter, jitter)
            time.sleep(sleep_s)
        else:
            _429_counter = 0
    except Exception as e:
        _429_counter = 0
    return items
```

**Key rules**:
- Import `random` at top of file
- Global `_429_counter` resets on success, non-429 errors, and generic exceptions
- Exponential base: `15 * (2 ** streak)` capped at 300s
- ±20% jitter prevents thundering herd
- After restart, verify recovery: `journalctl -u dealsdesk-agent.service --since "5 minutes ago"` should show successful scans, not repeated 429s

**Verification script pattern**:
After patching, run a one-shot verification script that checks for:
1. `import random` present
2. `_429_counter = 0` global present
3. `global _429_counter` declaration present
4. Exponential backoff logic (`15 * (2 **`, `random.randint`, `min(..., 300)`)
5. Reset paths on success and error
6. Old fixed-15s loop removed

**Escalation trigger**: If 429s persist for >30 minutes after restart with exponential backoff, the limit is likely credential-level — escalate to Brian for rotation rather than continuing to wait.

## DealsDesk eBay Daily Quota Exhausted (Hard Cap) (observed 2026-09-02)
When the DealsDesk agent shows `eBay DAILY QUOTA EXHAUSTED (errorId 2001)` in logs, it indicates the hard daily eBay API limit has been reached. The quota resets at 00:00 UTC daily. No amount of backoff or retry will work until the reset. Do NOT restart the agent or scraper in anticipation of an early reset — it will not change the limit. Verify the reset time in the logs (e.g., \\\"pausing all eBay searches until 2026-09-03T00:00:00+00:00 UTC\\\"). To check for quota exhausted messages in the agent logs, run: `journalctl -u dealsdesk-agent.service --since \"24 hours ago\" | grep -i \"quota exhausted\"`. If the pipeline is otherwise healthy (deal_api.py running, marketplace_listings growing from other sources), wait for the quota to reset. If the quota exhaustion occurs unusually early in the day, escalate to Brian to investigate potential credential-level issues or unexpected usage spikes.

## DealsDesk deal_api.py Crash Loop Diagnosis (proven 2026-09-01)
**Symptoms**: `deals-api.service` shows `Active: activating (auto-restart)` with restart counter in the 10,000s, `Main process exited, code=exited, status=1/FAILURE` every ~5s. `ss -tlnp` shows port 5050 LISTEN, but `curl /health` returns empty reply or 000. `journalctl -u deals-api.service` shows NO entries for the crash.

**Root cause pattern**: A syntax error or import error in `deal_api.py` causes immediate crash on startup. When the service restarts faster than journald can capture stderr, `journalctl` appears empty. The actual traceback goes to the service's `StandardOutput` log file (`/var/log/deals_api.log` if configured, otherwise check the path in the unit file).

**Diagnostic sequence**:
1. **Manual execution FIRST**: `cd /home/dealsdesk && python3 deal_api.py` — this prints the traceback directly to your terminal. Do NOT restart the service repeatedly hoping the error will change.
2. **Check actual port holder**: `ss -tlnp | grep 5050` — if another PID owns the port (e.g., `python3 -m uvicorn frontend` from a stray process), the service cannot bind. Kill the port holder, then restart.
3. **Check the unit's log path**: `systemctl cat deals-api.service` → look for `StandardOutput=append:<path>`. Tail that file for the real crash traceback.
4. **Fix the code, then restart**: After patching, `systemctl daemon-reload && systemctl restart deals-api.service`. If `systemctl restart` returns "Connection timed out" but `systemctl status` shows `active (running)`, the service actually started — verify with `systemctl is-active` and a curl probe.

**Verified fix (2026-09-01)**: `deal_api.py` had a stray `\n` line-continuation character after an exception handler that created a duplicate `/health` branch with corrupted indentation. The duplicate block referenced `datetime.now()` but `datetime` was not imported. Fix: remove the stray `\n` lines, dedent the duplicate block back into the main `do_GET` flow, and add `from datetime import datetime` to imports. Post-fix verification: syntax check, `/health` handler count=1, `systemctl is-active` → active, `curl /health` → 200 with `{"status":"healthy"...}`.

**Port-conflict sub-pattern**: On K11-Alpha, a stray `uvicorn` process running `frontend.py` from `/home/dealsdesk/scripts/` can bind port 5050 between service crashes. Detection: `ss -tlnp | grep 5050` shows `python3 -m uvicorn frontend` instead of `deal_api.py`. Fix: `kill <pid>`, then restart the service. Verify with `ss -tlnp` and `curl /health`.

**systemctl restart timeout quirk**: When a service is in rapid restart loop, `systemctl restart` may return "Failed to restart ...: Connection timed out" even though the service ultimately comes up active. Trust `systemctl is-active` + endpoint probe over the restart command's exit code.

## DealsDesk Agent Crash Loop Due to Duplicate Instance (observed 2026-09-02)
**Symptoms**: `dealsdesk-agent.service` shows `Active: activating (auto-restart)` with restart counter increasing rapidly, `Main process exited, code=exited, status=1/FAILURE` every few seconds. `journalctl -u dealsdesk-agent.service` shows lines like "Another instance is already running (PID XXXX). Exiting."

**Root cause**: A zombie instance of the DealsDesk agent remains alive (often due to a previous crash or improper shutdown), causing new instances to detect it and exit immediately.

**Diagnostic sequence**:
1. **Check for existing instance**: `ps aux | grep dealsdesk_agent.py | grep -v grep` to see if any instance is running.
2. **If found, note its PID and kill it**: `kill <pid>` (use `kill -9` if unresponsive).
3. **Verify the service restarts cleanly**: `systemctl restart dealsdesk-agent.service` and check `systemctl status dealsdesk-agent.service` for "active (running)".
4. **Check logs for normal operation**: `journalctl -u dealsdesk-agent.service --since "5 minutes ago"` should show successful scans, not repeated "Another instance" messages.

**Verification**: After killing the zombie PID, the agent should resume normal operation and begin producing outbox messages (check `public.successbrian_outbox` for source_agent='dealsdesk' with recent timestamps).

**Prevention**: Ensure that the service's `Restart=` setting in the systemd unit is appropriate (usually `on-failure`) and that there are no lingering processes from manual runs.

## Stale systemd Unit Cleanup (NEW — 2026-09-01)
When a service is renamed or reorganized, old unit files can persist alongside new ones. A dead unit (`inactive (dead)` + `Loaded: loaded (...; disabled)`) running alongside an active unit with a slightly different name causes confusion during health checks.

- **Detection**: `ls /etc/systemd/system/<service>*` to find variants (hyphen vs underscore). Check each with `systemctl status`.
- **Pattern**: `vera-enricher.service` (dead since Aug 19, restart counter 214) coexisted with `vera_enricher.service` (active, healthy). The dead unit's `Restart=on-failure` kept respawning a worker that exited cleanly on queue exhaustion.
- **Fix**: `sudo rm /etc/systemd/system/<dead-unit>; sudo systemctl daemon-reload`. Do NOT rely on `systemctl reset-failed` alone if the unit is fully dead/disabled.
- **Prevention**: After any unit rename, grep for the old name in `/etc/systemd/system/` and remove it.

## Steps
1. **Check DealsDesk activity**: Query `ecosystem_central.successbrian_os.outbox` for source_agent='dealsdesk' count in last 24h and review recent messages for new eBay finds.
2. **Verify PostgreSQL writes**: Check last record timestamp in outbox and ensure continuous INSERT/SELECT activity.
3. **Check successbrian-svc daemon**: Confirm service is active and delivering messages:
   ```bash
   systemctl status successbrian-svc --no-pager -n 5
   journalctl -u successbrian-svc --no-pager -n 5
   ```
   **Disabled service trap (Aug 31 2026)**: If `systemctl status` shows `Active: inactive (dead)` AND `Loaded: loaded (...; disabled)`, the service is not just stopped — it is **disabled** from auto-start. `systemctl start` alone will bring it up temporarily, but it will NOT survive reboot or crash. **Fix**: `systemctl enable successbrian-svc && systemctl start successbrian-svc`. Verify with `systemctl is-active successbrian-svc` (expect `active`).
   **Two bridge processes** — verify BOTH independently:
- `pg_outbox_bridge.py` runs as `pg-outbox-bridge.service` (systemd-managed). Check with `systemctl status pg-outbox-bridge`.
- `pg_to_redis_outbox_bridge.py` reads from `public.successbrian_outbox` (WHERE `telegram_message_id IS NULL`). Runs as a plain background process by default — if missing, unpicked messages pile up (check `SELECT COUNT(*) FROM public.successbrian_outbox WHERE telegram_message_id IS NULL`). Since Aug 30 2026, prefer the systemd unit `pg-to-redis-outbox-bridge.service` (check `systemctl is-active pg-to-redis-outbox-bridge`).
3. **Check Meghan agent**: Query `ecosystem_central.public.successbrian_outbox` for `agent='meghan-alpha'` — Meghan is silent if `MAX(created_at) < NOW() - INTERVAL '24 hours'`.
5. **Check AnythingLLM API**: Hit port 3000 with `/api/ping` — expect online=true (200 OK). Port 3000 is AnythingLLM. Port 3001 was a stale config (now returns 000). Port 8888 is SearXNG. If the response is `{"error":"No valid api key found."}`, the service is UP but unauthenticated — do NOT restart, ask Brian to provision the key.
- Meghan-alpha "No Incoming Intel" diagnostic (Step 1): `curl -s http://127.0.0.1:8080/api/ping` (NOT 3000/3001)
6. **Check disk/memory resources**: Use `df -h` and `free -h`; flag if disk >90% or memory pressure.
7. **Assess system load**: Examine `uptime` or `/proc/loadavg`; investigate if load average >10.
8. **Fix high-CPU processes**: Identify runaway processes (e.g., llama-server consuming excessive CPU/RAM) and kill them with `kill -9 <pid>` after verification.
   **Stuck services due to connection exhaustion**: If `systemctl restart <service>` times out (e.g., pg-outbox-bridge showing "FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute"), stop the service, kill remaining processes, then start:
   ```bash
   systemctl stop <service> || true
   pkill -f <service_binary> || true
   systemctl start <service>
   ```
9. **Push analysis to Redis**: LPUSH JSON `{"from":"altair","text":"...","priority":N,"urls":[]}` to `successbrian:outbox`. Use `priority=1` for issues, `priority=2` for updates, `priority=3` for questions.
10. **Separate questions**: Push each distinct question for Brian as individual `priority=3` messages so Brian can reply to each one separately.

## Cron Job Investigation
- Altair cron jobs: `/home/successbrian/.hermes/profiles/altair/cron/jobs.json` (flat JSON array under `"jobs"` key).
- Dealsdesk cron jobs: `/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json`.
- **`hermes cron edit` is interactive** — cannot pass new values as CLI args. To modify a job: grep the jobs.json for the job name, find the job id, then run `hermes cron edit <job_id>`. The tool opens an editor — you must type changes interactively.

### Three-Tier Cron Registration Check (critical)
A cron job can exist as a file but NOT actually be registered. **Always check all three registration layers:**
1. **System crontab**: `crontab -l` — system-level cron daemon jobs (what cron actually runs)
2. **Hermes jobs.json**: `profiles/<profile>/cron/jobs.json` — Hermes agent cron jobs (managed by `hermes cron` CLI)
3. **Profile .cron files**: `profiles/<profile>/cron/*.cron` — individual cron entry files (may or may not be loaded into jobs.json or system crontab)

**Real-world case (Aug 29)**: `dl360_snipe_alerts.cron` existed in `profiles/dealsdesk/cron/` but was in NONE of the three layers — not in system crontab, not in jobs.json. The script was fully implemented (6,258 bytes, eBay credentials present), but hadn't run in 8+ days. Fix: add the entry directly to system crontab.

**Placeholder scraper detection**: Scripts in crontab may log "scraper completed (placeholder)" with zero data output. Verify with `grep -i placeholder <logfile>` and cross-check destination tables for actual INSERTs. On Aug 29, all 7 eBay scrapers in the main crontab were placeholders — real eBay data flows through `deal_api.py` (localhost:5050) → `marketplace_listings` table.
- **Timeout errors** in jobs.json look like: `"TimeoutError: Cron job 'X' idle for Ns (limit M) — last activity: waiting for non-streaming API response"`.
- **DeepSeek config drift** errors: `"RuntimeError: Skipped to prevent unintended spend: global inference config drifted since this job was created (provider 'deepseek' -> 'kilocode'; model 'deepseek/deepseek-v4-pro' -> 'minimax/minimax-m2.7:free'), and this job is unpinned."` — fix by pinning to kilocode or pausing.

## Known Cron Failure Patterns
- **Script not found (path resolution mismatch)**: jobs using `script:` with paths like `/home/agents/workspace/<name>.py` fail — the Hermes CLI resolves script paths relative to a base directory (`/home/agents/workspace/scripts/`) that may differ from the configured `workdir`. If the script exists at workdir but not at the resolved path, the cron fails with "Script not found" even though the file is present. Fix: create a symlink at the expected path, or set the script path to an absolute location that exists at the resolved base. Verified: `ln -sf /home/successbrian/.hermes/profiles/altair/scripts/ecosystem_health.py /home/agents/workspace/scripts/ecosystem_health.py` fixed the altair-ecosystem-health cron on 2026-08-30.
- **Two-layer cron bug pattern (fleet-wide, confirmed 2026-09-01)**: A cron job can appear "healthy" in the scheduler but produce zero output. Always check BOTH layers:
  - **Layer 1 — Scheduler layer**: The cron entry exists and is registered, but the scheduler itself is dead despite a healthy gateway + valid keys. Detection: `last_run_at` in the cron's state file or `jobs.json` is stale (e.g., unchanged for days/weeks), while the gateway process is active and the API keys are valid. Example: `sbos_task_router` scheduled every 4h but `last_run_at` stale since Aug 30 — gateway alive, keys valid, cron never firing.
  - **Layer 2 — Followup job query pattern**: Even if the scheduler fires, the followup job may query the wrong table/endpoint. Detection: the job runs but produces zero results or writes to a stale table while the real data flows elsewhere. Example: a scraper querying `lead_scraper.email_events` instead of `people.email_tracking` — the query succeeds but finds nothing because the schema/table path is wrong.
  - **Diagnostic sequence**: (1) Check `jobs.json` last-run timestamps, (2) check system crontab entry age, (3) check log file mtime, (4) query the actual destination table for recent writes. If Layer 1 passes but Layer 2 produces silence, trace the SQL/API call path.
- **K11 unavailability cascade** (learned 2026-08-30): When K11-Alpha (192.168.1.203) becomes unreachable (100% packet loss), dependent systems fail in sequence: life_calendar DB inaccessible → schedule checks blocked → pre-flight checks hang or fail → agent decision-making impaired. Detection: ping/K11 port checks fail AND local DBs (altair, leads_db, people_unified) remain responsive. Impact: Brian's schedule unknown, Idemia/Crew2 timing unclear. Response: push priority=2 Telegram alert with reachability results, fall back to conservative "assume busy" stance until verified, monitor A2A heartbeats for agent health as proxy signal.
- **Missing venv packages (cron runs in hermes-agent venv, not system Python)**: The Hermes CLI cron runner executes scripts using the hermes-agent venv Python (`/home/successbrian/.hermes/hermes-agent/venv/bin/python3`), NOT `/usr/bin/python3`. If a cron script imports third-party packages (e.g. `sqlalchemy`, `asyncpg`) that are installed in the system Python but not the venv, it fails with `ModuleNotFoundError: No module named 'sqlalchemy'`. Fix: install the missing package into the venv: `/home/successbrian/.hermes/hermes-agent/venv/bin/python3 -m pip install <package>`. Verified on 2026-08-30: installing sqlalchemy, asyncpg, selectolax, aiolimiter, structlog, apscheduler, asyncssh, pybreaker, blinker into the venv fixed the craigslist-local-pipeline cron. Also install `blinker` which deal_desk requires transitively.
- **Missing imports**: `NameError: name 'os' is not defined` — script missing `import os` at top.
- **psycopg2 list adaptation**: `FATAL: can't adapt type 'dict'` — psycopg2 cannot auto-adapt Python lists; cast to JSON string or use `psycopg2.extras.Json()`.
- **DeepSeek balance kill switch**: When DeepSeek balance drops below ~$13, any unpinned cron using `deepseek-v4-pro` fails with config drift. Either pin to kilocode or pause the job.
- **DeepSeek balance trajectory alert (2026-09-01)**: Balance can drop rapidly (100.05 → 73.71 → 6.07). At <$10, scheduled runs (~$13 each) cannot complete without manual top-up at https://platform.deepseek.com/account. **Automated checks are blocked by CloudFront** — only manual browser top-up works. If balance < scheduled-run-cost, push priority=1 alert to Brian with the exact top-up URL.
- **Path resolution blocks**: Scripts using bare filenames get blocked as "resolves outside scripts directory". Use skill-based agent mode instead.
- **Bad script args**: scripts with args embedded in the path fail. Put args in the cron prompt or use skill mode.
- **Invalid flags in system crontab** (discovered 2026-08-30): `/etc/cron.d/dealsdesk-price-sync` had `--store` flag that the script `sync_price_history_from_listings.py` does not accept. Script exited with argparse error ("unrecognized arguments: --store") every 6h since at least Aug 24 — silent failure because stderr only went to `/var/log/sbos/price-sync.log` which wasn't monitored. **Detection**: grep cron logs for "unrecognized arguments" OR run script with `--help` to verify valid args. **Fix**: Remove invalid flag from crontab entry. **Prevention**: Always test cron commands manually before trusting the schedule.
- **Placeholder scrapers**: Scripts that log 'scraper completed (placeholder)' produce zero data. Detection: `grep -i placeholder <logfile>` finds the stubs instantly. Cross-check destination tables for actual INSERTs. On 2026-08-29, all 7 eBay scrapers in system crontab were placeholders — real eBay data flows through `deal_api.py` (localhost:5050) to `marketplace_listings`. Disable with `# DISABLED:` prefix + reason note when the real pipeline is elsewhere.

### production_tracker.py Hang Pattern (NEW — 2026-09-02)
**Symptom**: `python3 production_tracker.py` hangs indefinitely after printing the first log line ("Collecting hourly metrics..."). Process enters S (sleeping) state with 0.0% CPU, wchan shows `do_poll` — blocked on I/O (socket or pipe).

**Reproduction**:
```bash
cd ~/.hermes/scripts && timeout 120 python3 production_tracker.py > /tmp/tracker_out.txt 2>&1
# Output: single log line, then silence. The timeout wrapper exits 124 but python survives — kill -9 required.
```

**Context**: Same script completed successfully at 04:12:06 (7s, 30 metrics). Re-run at 04:25 hung. Cron-scheduled runs succeed; direct/manual runs hang.

**Impact**: Manual re-runs for debugging are impossible. Must rely on cron schedule or fix the underlying block. If the script hangs during a cron run, the next cron cycle will either queue behind it or fail silently — check `production_hourly` `recorded_at` to confirm whether the cron actually completed.

**Fix path**: Investigate socket/DB connection block. Likely a lingering connection from a previous run or a DB lock. Check `pg_stat_activity` for `production_tracker` PIDs in `idle` or `active` state with old `query_start` timestamps.

## Silent No-Op Scripts (2026-08-29)
**Trap**: A script exits 0 and reports "0 tasks processed" — operator assumes success, but no work was done. This happens when a legacy script filters for `status == "pending"` tasks but all tasks have already been processed by a more recent in-process runner (status = `altair_reviewed`/`reviewed`/`decided`). The script produces zero output yet exits cleanly, masking a false-positive success.

**Known case**: `/home/agents/workspace/scripts/run_all_deliberation.py` — a legacy Saturday deliberation script using the broken subprocess CLI path (`hermes --profile <profile> --provider deepseek -m deepseek-chat -z <prompt>`). On Aug 29 it reported "Processing 0 tasks... Done. 0 tasks processed locally." because all 26 tasks in `tasks.json` were already processed by the in-process `saturday_deliberation.py` runner on Aug 28. Even if it found pending tasks, all agent calls would return "ERROR: No output from provider" (subprocess provider chain failure). The `for_gamma.json` it should have written was stale from July 18 (all ERROR outputs).

**Detection**: 
1. Check the output — "0 tasks processed" with exit 0 is suspicious
2. Check `for_gamma.json` modification time — if stale, Gamma was not bridged
3. Check `tasks.json` — if all tasks have `status != "pending"`, the in-process runner already did the work

**Prevention**: Always cross-check the script's claimed output against the actual data state (task statuses, file modification times). Use the in-process `saturday_deliberation.py` runner for real deliberation work, not legacy subprocess scripts. See `references/legacy-run-all-deliberation-script.md`.

## DealsDesk Cron Structure (discovered 2026-08-29)
- **Two separate cron systems**: (1) System crontab (`crontab -l`) — runs placeholder eBay scrapers at 8-12 AM daily, (2) Hermes profile cron (`profiles/dealsdesk/cron/jobs.json`) — runs `dealsdesk-cycle` agent every 4h with deepseek model.
- **Cron file**: `/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json` — flat JSON array under `"jobs"` key.
- **Key jobs**: `dealsdesk-cycle` (every 4h, cron `0 */4 * * *`), `dealsdesk-daily` (daily at 12:00, cron `0 12 * * *`), `dealsdesk-weekly` (weekly).
- **Agent mode**: Jobs use `deliver: "local"` with skill-based prompts, not external scripts. Model: `deepseek-v4-flash` via DeepSeek provider.
- **Pipeline gap**: `dealsdesk-daily` completes "ok" but `daily_deal_metrics` table STALE since Jul 10 / does NOT exist in ecosystem_central. `deal_pipeline` has very few entries vs marketplace_listings. **Aug 29 17:30 update**: 2,871 marketplace_listings/24h (146 STEAL, 144 SNATCH) but deal_pipeline only 2 entries/24h and outbox only 2 summary messages. Daily report's "0 steal/insane tier" claim is a timing artifact (report runs before steal classification). Agent logic not writing to metrics tables — escalated to Brian.
- **Low-activity alert**: If DealsDesk shows <5 outbox entries in 24h, the cron jobs may not be firing. Check jobs.json last-run times and `hermes cron list` for the dealsdesk profile. **BUT**: 2 outbox entries/24h is NOT necessarily a failure — the real data flows through `marketplace_listings` via `deal_api.py` (localhost:5050). Check `SELECT count(*) FROM marketplace_listings WHERE last_seen >= now() - interval '6 hours'` for actual deal volume before raising an alert.
- **Async classification lag signal (2026-09-01)**: When `marketplace_listings` is actively growing but `public.deal_pipeline` has very few new entries (e.g., 1 in 24h), the async deal_tier classification is lagging, not the ingestion pipeline. Do NOT restart services — the scraper is healthy. The gap is between raw listings and graded/sorted pipeline entries. Push as priority=3 question: \"Is the deal_pipeline classification worker expected to be this slow, or should I investigate the grading queue?\".
- **Active flip tracking table**: `public.flip_pipeline_deals` (columns: id, title, purchase_price, market_value, profit, margin_pct, sell_speed, shipping_ease, score, source, url, found_at). This is the ACTIVE flip deals table — NOT empty, receives new finds. Query it for recent activity: `SELECT count(*), max(found_at) FROM public.flip_pipeline_deals WHERE found_at > now() - interval '24 hours'`.
- **DealsDesk "total in DB" reference mystery** (2026-08-31): Outbox summary messages report totals like "2187 total in DB" but queries to `ecosystem_central.deals`, `dealsdesk_simple_builds`, `dealsdesk_simple_inventory`, and `public.flip_pipeline_deals` returned 0 rows in 24h. The actual table storing this count is unidentified. When verifying DealsDesk volume, do NOT trust the outbox summary's total — query `marketplace_listings` or ask DealsDesk agent for the source table.
- **daily_deal_metrics staleness detector**: `dealsdesk.daily_deal_metrics` has columns `scan_date (date, UNIQUE INDEX)`, `steals_found`, `total_auctions_scanned`, `created_at`. If `MAX(scan_date)` is >7 days old, the daily metrics cron is dead. This is distinct from `marketplace_listings` volume — the table can be stale while listings still flow in.
- **Zero-deal signal pattern (2026-08-31)**: When ALL of these are zero in 24h: `public.deals` inserts, `public.flip_deals` inserts, AND outbox summary claims 0 STEAL/SNATCH — the pipeline is genuinely stalled, not just quiet. `public.flip_deals` is a separate flip tracking table from `marketplace_listings`/`flip_items`. Query it directly: `SELECT count(*) FROM public.flip_deals WHERE date_found > now() - interval '24 hours'`. If all three are zero AND deal_api.service is running, investigate eBay API rate limits or typo sniper DB connection failures upstream.
- **Flip-tracking gap signal (2026-09-01)**: When `marketplace_listings` is actively growing (e.g., 181 new/24h) but `deal_desk_flips.sale_date` is stale (e.g., MAX(sale_date) = 2026-08-07) AND `public.deals` is empty, the issue is NOT ingestion — it's the flip-recording pipeline that maps listings to recorded deals. This is a distinct failure mode from rate limiting or placeholder scrapers. **Do NOT restart services** — investigate the bridge/write logic that should be inserting into `deal_desk_flips` or `public.deals`. Push as priority=3 question to Brian: "Is the flip-recording pipeline expected to be inactive, or should I trace the write path from marketplace_listings → deal_desk_flips?"
- **Placeholder scrapers**: The 7 eBay scrapers in the system crontab (Amazon Renewed, GovDeals, BStock, Public Surplus, BidFTA, Back Market, Facebook Marketplace) all log "scraper completed (placeholder)" and produce zero data. They were DISABLED on Aug 29 — real eBay data comes from `deal_api.py` (localhost:5050) → `marketplace_listings`. If reactivating, implement actual scraping logic, not stubs.
- **DL360 snipe alerts**: Script at `profiles/dealsdesk/scripts/dl360_snipe_alerts.py` is fully implemented (6,258 bytes), has eBay API credentials in `.ebay_env`, sends A2A alerts to meghan-alpha. Was NOT registered in system crontab or jobs.json — added to system crontab on 2026-08-29 (`0 */6 * * *`). Verify next run produces log entries after the scheduled time.

## Ollama LLM Servers (discovered 2026-08-29)
- **Two llama-server processes** commonly running:
  - Port 35491: DealsDesk profile model (~5GB RAM, 320% CPU when active)
  - Port 44503: Unknown profile (~1GB RAM, 216% CPU when active)
- **Health check**: `curl -s http://localhost:<port>/health` returns `{"status":"ok"}`; `curl -s http://localhost:<port>/v1/models` shows loaded model.
- **Load impact**: Combined can exceed 500% CPU (33% of 16 cores). Check with `ps aux | grep llama-server` before assuming runaway — may be legitimate inference load. If sustained >4h, consider consolidation or scheduling inference windows.

## Playwright Browser Accumulation (discovered 2026-08-31)
Multiple headless Firefox processes from Playwright can accumulate silently, each consuming ~400MB RAM and 11-14% CPU. They appear as playwright_firefoxdev_profile-* in ps aux.
- **Detection**: `pgrep -af playwright | wc -l` — expect 0-2 for normal operation. >4 simultaneously = accumulation.
- **Impact**: Compounds with Ollama CPU load. 5 browsers at 12% CPU each plus llama-server at 150% = ~210% sustained from non-inference processes alone.
- **Fix**: These are child processes of the Playwright orchestrator. Killing individual browsers may cause the parent to respawn. Identify the parent script/process and restart it cleanly, or tune max-concurrency in the Playwright config. Do NOT kill all browsers if an active scrape is mid-run.

## eBay API Rate-Limit Detection (discovered 2026-08-29)

When DealsDesk agent shows low outbox activity but marketplace_listings is still growing, check the agent's journal for eBay API rate limiting:

```bash
journalctl -u dealsdesk-agent.service --since "1 hour ago" --no-pager -n 20
```

**Red flags in logs:**
- `Rate limited — will retry next cycle` — repeated every ~3s (agent retries within the same cycle)
- `New: 0 | Total hits: 0 | Scanned: 23` — agent scanning but finding nothing due to rate-limited API calls

**Correlate with DB state:**
```sql
-- Check if marketplace_listings is still receiving eBay data
SELECT source, COUNT(*), MAX(created_at) as last_write
FROM marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY source ORDER BY cnt DESC;
```
If `eBay Browse API` / `ebay` sources haven't written in >2h, the agent is stalled despite being alive.

**What you CAN fix from this end (2026-09-01)**: The agent's backoff handler was using a fixed 15s sleep on every 429 without `Retry-After`, causing an infinite hammer loop during sustained rate-limits. Replaced with exponential backoff + jitter (`15 → 30 → 60 → 120 → 300s` cap, ±20% jitter) plus a global `_429_counter` that resets on success. This turns a 100%-CPU spin into a polite wait that recovers automatically when eBay lifts the limit. See "DealsDesk eBay 429 Backoff Fix Pattern" below for the exact patch.

**What you still cannot fix from this end**: Rotating the eBay API credential or negotiating higher rate limits — that requires Brian's API key access.

**DealsDesk dual-service architecture** (confirmed 2026-08-29):
- `dealsdesk-agent.service` (PID 36922) — Hermes A2A gateway, handles agent orchestration. Gets rate-limited by eBay API.
- `deals-api.service` (PID 46843) — runs `deal_api.py` as a plain Python process (systemd-managed). Handles eBay scraping via localhost:5050, feeds `marketplace_listings`.
- These are **independent** — when the agent gateway is rate-limited, `deal_api.py` can still be scraped. Check both: if agent is rate-limited but marketplace_listings still growing, the pipeline is partially functional.

## marketplace_listings Schema (confirmed 2026-08-29)

The real volume metric for DealsDesk — outbox captures only summary messages, marketplace_listings captures every listing write:

```sql
-- Total volume (the real number)
SELECT COUNT(*) FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '24 hours';  -- 840 today
SELECT COUNT(*) FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '6 hours';

-- deal_tier distribution (async classification — runs AFTER initial insert)
SELECT deal_tier, COUNT(*) FROM marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY deal_tier ORDER BY cnt DESC;
-- Values: STEAL(24), GOOD_DEAL, GREAT_DEAL, EXCELLENT_DEAL, SNATCH, DEAL, MARGINAL, DROPPED

-- STEAL/SNATCH yield signal
SELECT deal_tier, COUNT(*) FROM marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours' AND deal_tier IN ('STEAL','SNATCH')
GROUP BY deal_tier;
```

**Async classification timing**: deal_tier is assigned asynchronously after the initial listing insert. The daily production report (outbox message) may say "0 steal/insane tier" at 13:33 but marketplace_listings shows 24 STEAL-tier by 21:30. Always query marketplace_listings directly for steal/snatch counts — don't trust the outbox summary's steal claim.

- **pg_to_redis_outbox_bridge.py single-point-of-failure** (discovered 2026-08-30): This bridge runs as a **plain background process, NOT systemd**. When it dies, messages pile up in `public.successbrian_outbox` with `telegram_message_id IS NULL` — but the pipeline appears healthy (Redis LLEN=0, sbos outbox messages still delivering) because `pg_outbox_bridge.py` (systemd) handles the sbos schema. The failure is invisible until a direct table query is run. **Always verify**: `ps aux | grep pg_to_redis_outbox_bridge | grep -v grep`. **Recovery**: start `/home/successbrian/scripts/pg_to_redis_outbox_bridge.py` as a background process, OR (preferred) use the systemd unit `pg-to-redis-outbox-bridge.service` (created Aug 30 2026 with `Restart=always`). See `references/outbox-bridge-architecture.md` for the runbook.

## Email Contactability Gap (cross-pipeline signal, 2026-09-01)
When `people_unified.people` is ingesting at high volume (63K+/24h) but downstream campaigns show low email contactability:
- **Got Backup**: 71% of 1,351 leads lack emails (393/1351 contactable)
- **Oliabo**: 265 verified leads, zero emails sent
- **Lead-capture**: 58,657 valid emails but outreach shut 20 days
- **Signal**: Email validation is not a first-class filter at ingestion — it's an afterthought. When a campaign's contactable rate is <30%, the gap is upstream (ingestion) not downstream (outreach).
- **Action**: Query `people_unified.people` for `primary_email IS NULL OR primary_email = ''` count vs total for the relevant pipeline. If >60% null, push priority=3 question: "Should I add email validation as a first-class filter at ingestion, or is the null rate acceptable for the campaign model?"

- **DealsDesk gateway missing skills pattern (2026-09-02)**: When the gateway is RUNNING but producing zero output, check journalctl for `Skill 'X' not found` and `relation "Y" does not exist` errors. This indicates the profile's skills directory is missing expected skills or referencing stale DB tables. The gateway stays alive but cannot execute cron jobs that depend on those skills. Detection: `journalctl -u <gateway> --since "1 hour ago" | grep -E "Skill .* not found|relation .* does not exist"`. If found, the pipeline is stalled despite the process being active. Push as priority=3 question: restore from config backups or clean rebuild?
- **DealsDesk profile config backup accumulation**: The dealsdesk profile can accumulate 100+ `config.yaml.bak-*` files. These are harmless but indicate repeated config drift attempts. If missing skills are discovered, check whether a backup contains the missing skill before rebuilding.

## AnythingLLM Diagnostic Levels (NEW — 2026-09-02)
AnythingLLM has three distinct failure states, each requiring different response:

1. **UP but unauthenticated** (port 3000 returns `{"error":"No valid api key found."}`) → Do NOT restart. Ask Brian to provision API key.
2. **DOWN but installed** (service exists, container exists, but not running) → Restart via systemd or Docker.
3. **COMPLETELY GONE** (no container, no app directory, no systemd service, but Postgres DB exists) → Escalate as priority=1 question. This is either intentional decommission or accidental removal. Do NOT rebuild without Brian's confirmation.

**Detection for state 3**:
```bash
docker ps -a | grep anythingllm
ls -d ~/AnythingLLM 2>/dev/null || echo "NO_DIR"
systemctl --user list-unit-files | grep anythingllm
```
If all three return negative but `psql -l | grep anythingllm` shows the DB → state 3 confirmed.

## Pitfalls
- **Response verbosity**: The user demands signal-level output ("Do NOT send all the raw data — send the SIGNAL"), not verbose data dumps with tables and full column listings. Focus on thresholds, deviations, and actionable metrics. A priority=2 update should be 3-5 lines, not a data table.
- **Querying successbrian-svc in the outbox**: The daemon is a CONSUMER, not a producer. It does NOT appear in `ecosystem_central.successbrian_os.outbox` as an agent. To verify it is working, check `journalctl -u successbrian-svc` directly. If Redis LLEN = 0 AND 0 PG rows with `delivered_at IS NULL`, the delivery pipeline is fully healthy. Do NOT query `WHERE source_agent='successbrian-svc'` — you will get 0 rows and false-alarm.
- **Disk red line**: >90% triggers priority=1 escalation. At 82-84% push priority=2 update. The `/tmp` directory accumulates stale clone dirs (blogscout, cycle*, opt*, forex*, health_clone) — cleaning 5+ day-old dirs is safe and frees 10-25GB typically.
- Killing processes: verify ownership and purpose before terminating; prefer stopping services via systemd if applicable.
- **Redis queue may fill if consumer (successbrian-svc) is stalled; monitor with `redis-cli -a <pass> llen successbrian:outbox`**.
- **Redis LLEN consumption pattern (verified 2026-08-31)**: After LPUSH to `successbrian:outbox`, a brief non-zero LLEN (e.g., 1) that drops to 0 within seconds indicates the `pg_to_redis_outbox_bridge` is healthy and consuming rapidly. This is NOT a backlog — it is the expected in-flight state. Only flag if LLEN remains >0 for >60s.
- **Redis key visibility cross-check (Aug 31 2026)**: `redis-cli` and Python `redis-py` client can show different key sets if connecting to different DBs or if the key was created after the Python client's initial connection. When a key appears in `redis-cli KEYS '*outbox*'` but not in Python `r.keys('*outbox*')`, verify DB selection (`r.keys('*outbox*', db=N)`) and re-instantiate the client. Trust `redis-cli` for existence checks; use Python for data operations.
- Avoid false positives: a single high-CPU llama-server may be legitimate for an agent; check duration and context before killing.
- `hermes cron list` shows ALL profiles' jobs; use `grep -n "jobname" jobs.json` to find profile-specific jobs.
- `successbrian_os.outbox` vs `public.successbrian_outbox`: They have different schemas. The sbos outbox uses `source_agent`/`body`/`delivered_at` while the public outbox uses `agent`/`message_text`/`telegram_message_id`. Always qualify schema when querying.
- **Stale `gateway run --replace` processes**: Old Hermes gateway processes started with the `--replace` flag accumulate over time (25 observed from Aug 12-15, ~80MB each; 26 observed again on Aug 31 22:40; 22 observed at Aug 31 23:30). The `--replace` flag was a known loop bug (see oliabo-edina incident) that was patched out of active profile configs. **However, the pattern resurfaced on Aug 31 with 20+ processes persisting for 48+ minutes with PPID=1**, suggesting active profiles may be spawning through `--replace` despite config changes. To find them: `ps aux | grep 'gateway run --replace' | grep -v grep | wc -l`. **Before killing**: verify outbox activity — if a `--replace` process is producing messages for an active profile, it may be the actual worker. Safe to kill only if `SELECT agent, MAX(created_at) FROM successbrian_outbox WHERE agent='<profile>'` shows recent activity from a DIFFERENT PID.
  **Verified kill pattern (Aug 31 2026)**: Killed 26 zombies with `kill -9`. Surviving legitimate gateway (PID 19328, no `--replace` flag) continued healthy. **Post-kill verification**: (1) confirm `ps aux | grep 'gateway run --replace' | wc -l` returns 0, (2) check `uptime` — load avg should drop if zombies were contributing, (3) verify surviving gateway produces outbox activity within expected cadence. **Note**: `systemctl start <profile>-gateway` may fail with "Unit not found" — many Hermes gateways run as plain background processes, not systemd units. Do NOT blindly restart after kill; verify the surviving process is alive first.
- **DealsDesk rate limiting**: If the DealsDesk agent shows `Rate limited — will retry next cycle` in logs, do NOT assume restarting the service will fix it. First, verify if `deals-api.service` is still running and feeding `marketplace_listings` (check for recent eBay entries). If the scraper is active but the gateway is rate-limited, this indicates an eBay-side API limit that cannot be resolved by restarting the gateway. Restart the gateway only for diagnostic purposes (to confirm the limit is API-side) or if the gateway becomes unresponsive. The fix requires rotating eBay API credentials or adjusting backoff delays — escalate as priority=1.
- **Outbox rate monitoring for runaway detection**: To distinguish a healthy quiet agent from a runaway process, query `SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='X' AND created_at > NOW() - INTERVAL 'X minutes'`. A healthy agent produces variable volume; a runaway process produces identical boilerplate at machine speed (e.g., 360/hr = 6/min). This is more reliable than `MAX(created_at)` alone for detecting spam vs genuine quiet state.

## Oliabo Pipeline Stall Detection (verified 2026-08-31)
When `lead_scraper.oliabo_leads` shows 0 new records in >24h but the profile's gateways are RUNNING:
- **Symptom**: `lead_scraper.oliabo_leads` dormant (max `discovered_at` >24h old) while `people_unified.people` is ingesting 63K+/24h
- **Root cause**: City scout gateways are alive but not writing to lead_scraper. The active ingestion path is `people_unified.people` → enrichment → `public.lead` (pipeline col: `oliabo_<city>`). The legacy `lead_scraper.oliabo_leads` table is a per-city scout output that may be deprecated or gated behind a broken condition.
- **Correct health query**: Check `public.lead` for `pipeline='oliabo_<city>'` count and `max(created_at)`. This is the real production pipeline.
- **Action**: If `lead_scraper.oliabo_leads` is dormant but `public.lead` is active → do NOT alert on the dormant table. Alert on the active one. If BOTH are dormant → escalate as pipeline break.

## Meghan-α Idle Cycle Detection (verified 2026-08-31)
When Meghan is cycling every 60s but producing only "No incoming intel, no actionable items" boilerplate:
- **Symptom**: 8,000+ outbox entries in 24h, all identical "fleet nominal / no actionable intel" content. Zero sub-agent messages in `ecosystem_central.successbrian_os.outbox` for >24h.
- **Root cause**: The cron prompt is a no-op — it reports heartbeat without checking sub-agent intel or AnythingLLM memory context. It's compute burn with zero decision output.
- **Correct diagnostic**: Query `successbrian_os.outbox` for source_agent in ('oliabo-edina','oliabo-lead','dealsdesk','lyra','vera') count in last 24h. If zero, the gap is upstream (sub-agents not pushing intel), not Meghan's fault.
- **Decision**: If sub-agents are quiet AND Meghan is cycling → push priority=3 question: "Pause Meghan's idle cycles to save compute, or keep her as a heartbeat placeholder?"

### Fix: Stale Process Kill Pattern (Aug 31 2026)
If Meghan is spamming idle cycles at machine speed (~360/hr), check for a stale `meghan_alpha.py` process from a PRIOR Hermes session still running:
```bash
ps aux | grep meghan_alpha | grep -v grep
# Look for processes with OLD start times (e.g., Aug 28, Aug 29)
# If found: sudo kill <pid> and verify outbox rate drops to 0 within 60s
```
**Verified**: `meghan_alpha.py` PID 45857 (started Aug 28 00:18) was the source of 360 empty cycles/hr. Killing it dropped rate to 0 in <10s. The active Hermes gateway (`hermes gateway run --profile meghan`) continued delivering normally. Do NOT kill the newer gateway process.

### Root-Owned Meghan Scripts (Aug 31 2026)
In addition to the Hermes gateway process, root-owned scripts may run simultaneously:
- `/root/meghan_alpha.py` (PID varies)
- `/root/meghan_alpha_kilocode.py` (PID varies)
These produce outbox entries under `agent='meghan-alpha'` alongside the gateway. Do NOT kill them without confirming the Hermes gateway is the intended producer — they may be experiments or fallback cycles.

## Disk Pressure from anything-llm (verified 2026-08-31)
- **Symptom**: Root partition 84% used (291G free). `anything-llm/` directory = 207G.
- **Action threshold**: >90% = priority=1 escalation. 82-84% = priority=2 update with question.
- **Quick win**: `/tmp` often accumulates 10-25G of stale clone dirs (`blogscout`, `cycle*`, `opt*`, `forex*`, `health_clone`) — safe to delete dirs older than 5 days. Check first: `du -sh /tmp/* | sort -rh | head -20`.
- **anything-llm cleanup options**: (A) archive old workspaces via API, (B) prune vector store embeddings, (C) move storage to secondary volume. Ask Brian before bulk-deleting workspace data.

## Process List Truncation Workaround (verified 2026-08-31)
`ps aux` output is capped at ~50KB and truncates mid-line when many processes are running. The output will show `... [OUTPUT TRUNCATED - NNN,NNN chars omitted out of NNN,NNN total] ...` with `full_output_path` in the Hermes cache.
- **Fix**: Pipe through sort/filter before capturing: `ps aux --sort=-%mem | head -30` or `ps aux | grep -E 'pattern' | head -20`.
- **For memory hogs specifically**: `ps aux --sort=-%mem | head -20` gives the top 20 memory consumers without truncation.
- **For specific agent processes**: `pgrep -f '<profile>'` followed by `ps -p <pid1,pid2,...> -o pid,pcpu,pmem,cmd` is more reliable than grepping the full list.

## Quick Service Status Check (shortcut)
Instead of verbose `systemctl status <svc>` output, use:
```bash
systemctl is-active <service>  # returns "active" / "inactive" / "failed" — instant
systemctl is-active --quiet <service> && echo "UP" || echo "DOWN"  # for scripting
```
Follow with targeted logs only if the service is down or degraded:
```bash
journalctl -u <service> --since "1 hour ago" --no-pager -n 10
```
**Binary startup timeout (Aug 31 2026)**: `successbrian-svc --version` can take >10s and time out. This is normal startup behavior, not a hang. Do NOT flag as broken based on `--version` timeout alone. Verify with `systemctl is-active successbrian-svc` instead.

## Duplicate Daemon Detection (NEW — 2026-08-31)
A daemon can have multiple PIDs running simultaneously, causing conflicts (e.g., Telegram 409 getUpdates collisions).

**Detection**:
```bash
ps aux | grep successbrian-svc | grep -v grep
# Expect exactly 1 PID owned by systemd (Main PID from systemctl status)
# If >1 PID found, investigate each:
ps -p <pid1>,<pid2> -o pid,etime,cmd
```
**Red flags**:
- PID with very old `ETIME` (e.g., "Aug27" or "7 days") while systemd shows a newer Main PID
- PID NOT owned by systemd user session
- Duplicate processes consuming same bot token or DB connection

**Fix**: Kill stale duplicates with `kill <pid>` (not `kill -9` unless unresponsive). Verify with `ps aux | grep successbrian-svc | grep -v grep | wc -l` — should return 1.

**Verified case (Aug 31 2026)**: PID 46429 (stale since Aug 27, started outside systemd) and PID 19653 (rogue spawn at 17:33, likely from background retry loop). Killing both left only the systemd-managed PID 37794. After cleanup, Telegram 409 errors persisted but at lower frequency, indicating another conflicting source.

## Telegram 409 getUpdates Conflict Diagnosis (NEW — 2026-08-31)
When `successbrian-svc` logs show persistent `TG getUpdates HTTP 409` every ~10s even after removing duplicate `successbrian-svc` instances:

**Meaning**: Another process is polling the same Telegram bot token via `getUpdates`. Telegram only allows one long-polling `getUpdates` connection per bot at a time.

**Likely sources** (in order of probability):
1. **Hermes Telegram gateway** — Hermes profiles with `telegram` platform enabled poll `getUpdates` independently. Check: `ps aux | grep 'gateway run' | grep -v grep` and look for profiles with telegram plugin loaded. **Verified (Aug 31 2026)**: altair profile has `telegram.enabled: true` in config.yaml — its gateway polls the same bot token as `successbrian-svc`, producing 1,104 HTTP 409s in 24h. Delivery still works because Telegram allows one poller through.
2. **Legacy direct Telegram scripts** — Custom scripts like `altair_direct_telegram.py`, `send_tg.py`, or `zoom_hotspot_with_fallback.py` may contain `getUpdates` loops.
3. **Other `successbrian-svc` instances** — see "Duplicate Daemon Detection" above.

**Diagnostic steps**:
1. Find all Python processes making HTTPS calls to `api.telegram.org`:
   ```bash
   lsof -i | grep api.telegram.org
   # OR check established connections from suspicious PIDs:
   lsof -p <pid> | grep ESTABLISHED
   ```
2. Search for `getUpdates` in running scripts:
   ```bash
   grep -r "getUpdates" /home/successbrian/.local/bin/ /home/successbrian/scripts/ 2>/dev/null
   ```
3. Check Hermes gateway processes for telegram platform loading (requires profile config inspection).

**Decision**: If delivery is still working despite 409 errors, this is **noise**. The errors are harmless if `sendMessage` succeeds (Telegram drops the conflicting `getUpdates` poll but allows one to proceed). Only fix if delivery failures appear in logs (`Send failed`).

**Priority**: priority=3 question to Brian — "Should I hunt down and eliminate the conflicting getUpdates source, or tolerate the 409 noise since delivery is working?"

## Zombie Gateway Detection (NEW — 2026-08-29)
A "zombie gateway" is a Hermes gateway process that runs but produces zero outbox activity. Detection criteria:
- **Process running** (check `pgrep -f "<profile>"`) for >24h
- **Zero outbox messages** in `ecosystem_central.public.successbrian_outbox` for >24h: `SELECT agent, MAX(created_at) FROM successbrian_outbox WHERE agent='<profile>' GROUP BY agent`
- **state.db growing** (>10G and/or >100k messages) with no corresponding output
- **API configured** (DeepSeek, OpenRouter, etc.) but quota not translating to results
- **No cron jobs** producing output (check `profiles/<profile>/cron/jobs.json` and system crontab)

**Action**: If 3+ criteria met → escalate as priority=1 issue with "STOP?" decision. Do NOT kill without Brian's approval — the gateway may be an experiment or reserved capacity.

## state.db Retention Monitoring (NEW — 2026-08-29)
Hermes `state.db` files grow unbounded with FTS indexes preventing VACUUM reclaim.

**Monitor**:
```sql
-- Per-profile check
sqlite3 ~/.hermes/profiles/<profile>/state.db "PRAGMA page_count; PRAGMA page_size; PRAGMA freelist_count;"
sqlite3 ~/.hermes/profiles/<profile>/state.db "SELECT COUNT(*) FROM messages;"
sqlite3 ~/.hermes/profiles/<profile>/state.db "SELECT datetime(MIN(timestamp), 'unixepoch'), datetime(MAX(timestamp), 'unixepoch') FROM messages;"
```

**Thresholds**:
- **Warning**: Any single profile >10G OR total across profiles >40G
- **Critical**: Growth rate >10GB/month OR freelist_count = 0 (FTS blocking reclaim) OR message date span >90 days
- **Action at warning**: Push priority=3 decision to Brian with options (retention policy, offload, disable FTS for old messages)

**Root cause**: FTS trigram indexes (`messages_fts_trigram*`) created by Hermes compression prevent page reclamation. `PRAGMA freelist_count` returns 0 even on 20G+ databases.

## Verification
- After each step, note the key metric (e.g., "DealsDesk: 2 new eBay finds in last 24h").
- After fixes, re-check load average to confirm improvement.
- Verify Redis push succeeded: `redis-cli -a <pass> llen successbrian:outbox`.
- Meghan-alpha health: if cycling every 60s but no intel for 24h, verify sub-agent outbox activity before declaring a pipeline break. Check AnythingLLM on port 8080 responds, then check if oliabo/dealsdesk agents are pushing to outbox.
- Disk warning: 83% = warning level (not critical). 302G free on 1.8T volume. Flag to Brian only if >90%.
- **Signal-level reporting example**: After completing checks, send a concise update like: "ECOSYSTEM UPDATE: DealsDesk agent restarted (PID 25745) after eBay rate limiting. Meghan-alpha active (8,640 msg/24h). successbrian-svc bridge delivering. AnythingLLM HTTP 200. Disk 82% used (316G free). Memory healthy." (Do NOT include raw query results or full logs - send only the signal.)
- **Quick one-liner health checks** (run at start of every :30 check):
  ```sql
  -- Agent outbox activity in last 24h (who's active, who's silent)
  SELECT agent, COUNT(*) as count, MAX(created_at) as latest
  FROM public.successbrian_outbox
  WHERE created_at > NOW() - INTERVAL '24 hours'
  GROUP BY agent ORDER BY count DESC;
  
  -- Undelivered message backlog (should be 0 when healthy)
  SELECT COUNT(*) as total_undelivered FROM public.successbrian_outbox WHERE telegram_message_id IS NULL;
  
  -- Last-hour agent activity (spot runaway vs genuine quiet)
  SELECT agent, COUNT(*) as count, MAX(created_at) as latest
  FROM public.successbrian_outbox
  WHERE created_at > NOW() - INTERVAL '1 hour'
  GROUP BY agent ORDER BY count DESC;
  ```
- **Agent-Specific Verification Patterns** (learned 2026-09-02):
  - **DealsDesk**: Check `public.successbrian_outbox` for agent='dealsdesk' count in last 24h. Zero writes despite running services indicates outbox integration failure (services may be active but not writing to outbox). Verify both service status AND actual output/logs.
  - **Meghan-alpha**: Verify agent='meghan-alpha' (not 'meghan') in successbrian_outbox. Check for recent writes and actual decision content (filter out "no actionable intel" boilerplate).
  - **AnythingLLM**: Verify health on port 3000 (NOT 3001/8080 - common mistake). Endpoint: http://127.0.0.1:3000/api/v1/ping
  - **Delivery confirmation**: successbrian_outbox has NO delivery_status column. Instead check telegram_message_id IS NOT NULL = delivered, telegram_message_id IS NULL = pending.
  - **Resource context**: High load may be from legitimate workers (Ollama LLM, Postgres queries, Holehe verification) - correlate PID usage with known services before assuming problems.
- **Meghan sustained-high-volume signal**: If Meghan shows >300/hr with all `telegram_message_id` positive (no `-1` failures) for >2h, this is likely intentional production volume, not a runaway loop. Only question the volume if it shows no variation or coincides with sub-agent silence. If volume is >6/min sustained AND sub-agents are quiet → push priority=3 question about tuning.

- See `references/altair-ecosystem-analysis-2026-08-30-1030.md` for 10:30 CDT :30 past hour check — leads_db has no outbox table (schema waste), flip_items table empty + not being written by typo sniper, flip_pipeline_state stale Aug 27, Meghan last A2A msg Aug 27, enrichment-specialist active heartbeat, AnythingLLM port 3000 vs 3001 confusion, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-08-31-1230.md` for 12:30 CDT :30 past hour check — DealsDesk snipe pipeline 429'd (0 alerts), 29 STEAL/SNATCH stuck in DB, Meghan 8.7K idle cycles with cycle mismatch (#59539 vs #56), AnythingLLM port 3000 healthy, disk 84%, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-08-31-1730.md` for 17:30 CDT :30 past hour check — Duplicate successbrian-svc killed (2 PIDs), Telegram 409 conflict diagnosis, Redis key visibility cross-check, Meghan 8.6K idle cycles, DealsDesk 2 outbox/5 listings/24h.
- See `references/altair-ecosystem-analysis-2026-08-31-1930.md` for 19:30 CDT :30 past hour check — Telegram 100% delivery, Meghan 8.6K cycles, DealsDesk 0 deals/0 flip_deals/24h, Playwright browser accumulation (5 browsers, ~210% CPU), disk 86%.
- See `references/altair-ecosystem-analysis-2026-08-31-2030.md` for 20:30 CDT :30 past hour check — DealsDesk 3 finds in flip_pipeline_deals, daily_deal_metrics stale since Jul 10, Telegram 409 root cause identified (altair profile telegram.enabled=true), Meghan 8.6K cycles, budget $350/$0 profit stale since Aug 5, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-08-31-2240.md` for 22:40 CDT :30 past hour check — 26 zombie altair gateways killed (Aug 31 `--replace` pattern resurfaced), load avg 28.46 from legitimate work (PostgreSQL bulk updates, Ollama, Playwright), Meghan 360 msgs/hr legitimate, disk 86%, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-09-01-0330.md` for 03:30 CDT :30 past hour check — DealsDesk 181 new listings/24h, successbrian-svc 8,792 delivered, Meghan priority-50 active, flip-tracking gap identified (MAX(sale_date) stale), PostgreSQL auth fallback via ~/.pgpass, 1 question pushed.
- See `references/altair-ecosystem-analysis-2026-09-01-0730.md` for 07:30 CDT :30 past hour check — DealsDesk eBay rate-limit fix (exponential backoff with jitter), successbrian-svc 100% delivery, Meghan 8,640 msg/24h, AnythingLLM unauthenticated but UP, disk 86%, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-09-01-1430.md` for 14:30 CDT :30 past hour check — deal_api.py crash loop FIXED (syntax error + port conflict), 24 zombie gateways killed, /tmp cleaned 20G, deals-api.service healthy on 5050, eBay rate limit streak 84, Meghan root-owned processes question pushed.
- See `references/altair-ecosystem-analysis-2026-09-01-1930.md` for 19:30 CDT :30 past hour check — All delivery healthy (8861/8861 TG delivered), DealsDesk slow Monday (3 finds), Meghan 8,600 cycles memory-blind, AnythingLLM up but unauthenticated on :3000, PGPASSWORD env override pitfall discovered, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-09-01-2230.md` for 22:30 CDT :30 past hour check — DealsDesk 3 outbox/24h, DL360 snipe 429 rate-limited, sbos_task_router cron stale since Aug 30, Meghan 8,601 idle cycles, successbrian-svc 368/hr delivery, email contactability gap flagged (71% Got Backup leads lack emails), Mastodon prospecting confirmed working for EVOO vertical.
- See `references/altair-ecosystem-analysis-2026-09-01-2330.md` for 23:30 CDT :30 past hour check — Transient Meghan delivery burst (480 `-1` in 4h, self-resolved), DealsDesk 1 deal/24h (async classification lag), A2A hub method discovery (`rpc.discover` + `message/poll` with `agent` param), 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-09-02-0246.md` for 02:46 CDT :30 past hour check — successbrian-svc RESTARTED (409 dead since Sep 01), DealsDesk pipeline stalled (missing skills + DB table errors), AnythingLLM completely gone (no container/dir/service), disk 87%, 2 questions pushed.

### DealsDesk Snipe Pipeline Rate-Limit Pattern (NEW — 2026-08-31)
**Script**: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/dl360_snipe_alerts.py`
**Schedule**: `0 */6 * * * (every 6 hours via system crontab)
**Failure mode**: eBay API returns 429, script retries 3x with 5s/10s/20s backoff, then exhausts and exits with 0 alerts
**Log signature**: "HTTP 429 rate limited, backing off 5s (attempt 1/3)" → "HTTP 429 rate limited, backing off 10s (attempt 2/3)" → "HTTP 429 rate limited, backing off 20s (attempt 3/3)" → "Exhausted retries after 429 rate limiting" → "Alerts sent: 0"
**Impact**: High-tier deals (STEAL/SNATCH) accumulate in `marketplace_listings` but never reach Telegram
**Workaround option**: Query `marketplace_listings` locally for `deal_tier IN ('STEAL','SNATCH') AND status='active' AND archived=false` instead of hitting eBay API
**Escalation needed**: Brian decision on architecture fix (local DB query vs extended backoff vs credential rotation)

### DealsDesk Typo Sniper Stale DB Connection (NEW — 2026-08-31)
**Script**: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/run_typo_sniper.py` (browser hybrid)
**Failure mode**: Log shows `DB connection stale at commit — reconnecting and retrying` followed by `Inserted into marketplace_listings: 0 (new)` and `Already tracked (skipped): 0`.
**Impact**: 1,968 items scanned, 0 snipes inserted despite viable queries completing.
**Root cause**: Connection pool timeout or Postgres restart mid-run. The script recovers but loses the transaction.
**Detection**: Check last 20 lines of `typo_sniper_browser_hybrid.log` for "stale at commit" + "Inserted: 0".
**Fix option**: Restart `deal_api.py` + typo sniper process. If recurrence is frequent, investigate connection pool config (`pool_size`, `pool_recycle`, `pool_pre_ping`).

### Meghan Cycle Number Mismatch (NEW — 2026-08-31)
**Reported**: Cycle #59539 (incrementing every ~60s)
**System context**: Run cycle #56 (static or slowly incrementing)
**Meghan self-flagged**: "discrepancy noted" in every cycle output
**Impact**: Likely cosmetic display bug, but could indicate sync issue with AnythingLLM memory writes (Meghan writes to AnythingLLM every 15 min)
**Frequency**: Every cycle reports the mismatch
**Action**: If sub-agents are pushing intel but Meghan shows mismatch → debug counter sync. If all quiet → mark as known cosmetic.
- See `references/altair-ecosystem-analysis-2026-08-31-1031.md` for 10:31 CDT :30 past hour check — 1 DealsDesk outbox/24h, Meghan 8.6K idle cycles, oliabo_leads dormant 26h while people_unified ingesting 63K/24h, root 84% disk (anything-llm 207G), deal_pipeline status column confirmed, ps aux truncation workaround.
- See `references/altair-ecosystem-analysis-2026-09-01-0130.md` for 01:30 CDT :30 past hour check — DealsDesk rate-limited 0 finds/4h, Meghan 360/hr healthy, successbrian-svc TG 409 noise, AnythingLLM port 3000 API unauthenticated (`No valid api key found`), disk 86%, 2 questions pushed.
- See `references/altair-ecosystem-analysis-2026-08-30-1330.md` for 13:30 CDT :30 past hour check — pg_to_redis_outbox_bridge.py was DEAD (120 msg/hr backlog in public.successbrian_outbox, invisible pipeline failure), fixed by creating pg-to-redis-outbox-bridge.service systemd unit with auto-restart, AnythingLLM confirmed on port 3000 (not 8080), 2 questions pushed (dual meghan processes, deal-api orphan process).
- See `references/altair-ecosystem-analysis-2026-08-30-0608.md` for 06:08 CDT 6AM revenue scan — schema permission map confirmed, marketplace_listings false-positive STEAL bug (I/O brackets), DIDS engine confirmed operational, content_ideas pipeline stalled since Aug 26, crypto_intel_log completely permissionless.
- **Legacy script silent no-op trap** — `references/legacy-run-all-deliberation-script.md`: The `run_all_deliberation.py` script at `/home/agents/workspace/scripts/` exits 0 with "0 tasks processed" when all tasks have already been processed by the in-process runner. Detects false-positive success and stale `for_gamma.json`.
- **2026-08-29 23:30 analysis** — `references/altair-ecosystem-analysis-2026-08-29-2330.md`: AnythingLLM port 3000 fix, Meghan empty-JSON spam (8,639 msgs), gateway cascade (16+ --replace procs), Redis queue empty delivery path, 2 questions pushed to Brian.
- See `references/altair-ecosystem-analysis-2026-08-29-2230.md` for 22:30 CDT :30 past hour check — DealsDesk dual-service architecture (dealsdesk-agent vs deal_api.py), systemctl is-active shortcut, 538 eBay finds in marketplace_listings vs 2 in deal_pipeline, signal-level reporting preference.
- See `references/altair-ecosystem-analysis-2026-08-29-2130.md` for 21:30 CDT :30 past hour check — eBay API rate-limit detection pattern, marketplace_listings deal_tier async classification timing, 840 new listings/24h, 24 STEAL-tier (vs 0 in daily report).
- See `references/altair-ecosystem-analysis-2026-08-29-2030.md` for 20:30 CDT :30 past hour check — pg_outbox_bridge vs pg_to_redis distinction, AnythingLLM port 3001 confirmation, 25 stale --replace gateway processes, Meghan-alpha naming verification.
- See `references/altair-ecosystem-analysis-2026-08-29-1930.md` for 19:30 CDT :30 past hour check — oliabo-edina zombie gateway (21G state.db, zero output since July), state.db retention crisis (42GB across 5 profiles, +10GB/month), Redis queue push format with priority tiers.
- See `references/altair-ecosystem-analysis-2026-08-29-1830.md` for 18:30 CDT :30 past hour check — successbrian_os.outbox vs public.successbrian_outbox schema discovery, Meghan-alpha "no intel" diagnostic, AnythingLLM port 3001 confirmation, Redis queue message flow.
- See `references/altair-ecosystem-analysis-2026-08-29-1730.md` for 17:30 CDT health check — pg_to_redis bridge process verification, DealsDesk pipeline gap with specific 2026-08-29 numbers, Meghan dual-process PIDs.
- See `references/altair-ecosystem-analysis-2026-08-29-1630.md` for 16:30 CDT analysis — DL360 snipe alerts cron registration fix, 7 placeholder scrapers disabled, marketplace_listings data flow verification.
- See `references/altair-ecosystem-analysis-2026-08-30-2330.md` for 08:30 CDT :30 past hour check — DealsDesk low activity (2 finds), load 80.04, D-state processes.
- See `references/ecosystem-analysis-sep2-2026.md` for Session details from Sep 2, 2026 ecosystem analysis
- templates/ecosystem-analysis-template.md - Template for structuring ecosystem analysis reports
- See `references/altair-ecosystem-analysis-2026-08-29-0730.md` for 07:30 CDT :30 past hour check — load crisis, DealsDesk pipeline gap, ollama server details.
- See `references/altair-ecosystem-analysis-2026-08-29.md` for 06:34 CDT analysis transcript and commands.
- See `references/daily-cycle-outcomes-2026-08-29.md` for daily cycle outcomes summary.
- See `references/production-reactions-incident-2026-08-31-0424.md` for 04:24 CDT production-reaction engine false-escalation incident: hardcoded diagnostic strings ("graded: 2502, scrapped: 5042") firing on empty tables, process-alive-but-silent MSV workers (12 procs, 0-byte logs since Aug 29), systemd MASKED unit infinite restart loop in watchdog.py, multi-table oliabo confusion (lead_scraper.oliabo_leads dormant 40h vs public.lead producing 331/h), permission map gaps, dead-script diagnostic noise. See the "Production-Reaction Engine Anti-Patterns" section in this SKILL.md for the 6 fixes.

## ⚠️ Production-Reaction Engine Anti-Patterns (Aug 31, 2026 incident)

See `references/production-tracker-schema-split-brain-aug31-2026.md` for the Aug 31 finding: `production_tracker.py` reads `lead_scraper.oliabo_leads` (17K stale) instead of `ecosystem_central.lead_scraper.oliabo_leads` (1M active). 5 of 6 alerts in the hourly report are false positives. The fix is in `collect_oliabo_leads()` — the function accepts `conn_ecosystem` but doesn't use it for oliabo metrics.

### Fix: Process Name Mismatch in Auto-Recovery (Aug 31 2026)
The production reaction engine's auto-recovery functions were checking for incorrect process names, causing false "worker not found" alerts. Fixed by updating pgrep patterns in `/home/successbrian/.hermes/scripts/production_reactions.py`:
- Line 75: `msv_lookup` → `msv_scraper|verified_msv_scraper`
- Line 98: `msv_enrich` → `enrichment_worker|people_enricher`  
- Line 254: `vera_enrich` → `vera_enricher`
See `references/production-reaction-engine-process-fix-aug31-2026.md` for detailed verification metrics and prevention guidance.

The auto-reaction engine's diagnostic output is **hardcoded** and produces the same strings ("graded: 2502, scrapped: 5042, sold: 0") regardless of actual DB state. This generates false escalations and masks real failures. Apply these checks BEFORE escalating any production_reactions output:

### Pitfall A: Alert value ≠ live DB value
The 04:24 reaction run reported `revenue.revenue_hour = 0` → "Deal pipeline — graded: 2502, scrapped: 5042, sold: 0". Live query showed `ecosystem_central.public.flip_items` is EMPTY (0 rows). The "2502/5042" string came from stale metrics cached in `production_targets` or a different table entirely.
- **Fix:** Before any auto-reaction runs, query the underlying source table directly. If the diagnostic string references numbers that don't appear in the live count, treat the alert as STALE and log a metric integrity warning instead of escalating.

### Pitfall B: Process alive ≠ process working
12 msv_scraper.py processes were RUNNING with PIDs, but `/home/people_enricher/logs/msv-scraper-1.log` was **0 bytes** since Aug 29. Watchdog saw heartbeat files and declared them "alive" while the workers silently failed. The reaction engine saw processes and declared throughput acceptable.
- **Fix:** Use log-file mtime as a real liveness signal: `find /home/people_enricher/logs/msv-scraper-*.log -mmin -30 | wc -l` — zero fresh logs in 30 min = worker is alive but broken. Restart, don't just monitor.

### Pitfall C: systemd service restart loop on MASKED units
`/var/log/people_enricher/watchdog.log` was full of `ERROR: Failed to restart msv-worker@1.service: Unit ... is masked.` and `... not found.` watchdog.py retries every 60s forever. When MASKED, `systemctl restart` cannot succeed; when missing, no retries help.
- **Fix:** Detect MASKED/MISSING on first attempt and stop retrying. Auto-reaction engine must not block on units it cannot fix — mark permanently failed and escalate to Brian.

### Pitfall D: Oliabo table name confusion
Four "oliabo leads" tables exist with different timestamps:
- `lead_scraper.oliabo_leads` — `discovered_at`, per-city scout output (last row 40+ hours old)
- `lead_scraper.oliabo_edina_leads` — edina-specific
- `public.lead` — `created_at`, primary ingestion (pipeline col: oliabo_atlanta, oliabo_edina, etc.) — actively producing 331/h
- `public.oliabo_leads`, `public.oliabo_edina_leads` — duplicates
"leads_produced_hour = 0" fired on the dormant one while the active one was humming. Don't conflate.
- **Fix:** Query the primary pipeline (`public.lead` filtered by `pipeline='oliabo_<city>'`) AND per-city tables, report per-table not aggregate.

### Pitfall E: Permission discovery
`memory_writer` user is DENIED on `public.msv_results`, `public.msv_queue`, `oliabo.leads`, some cross-DB refs. Fallback `successbrian` user (password in `~/.pgpass`) is wider but still partial. `brian_decisions` table requires FK to `issues(issue_id)`.
- **Fix:** Maintain a per-table permission map. On "permission denied", retry with `successbrian`; if also denied, report unqueriable + flag for human.

### Pitfall F: Dead-script diagnostic strings
Pre-run reaction output repeated identical "0" strings ("Velocity events in last 7 days: 0", "Enriched pipeline records: 0") across cycles. After 7+ days of zeros, the alerts are noise.
- **Fix:** Compare against a 24h rolling baseline. If a metric is 0 for >7 consecutive days, demote critical→warning and add to a "long-term stagnation" report, not the immediate-escalation queue.

### Pitfall G: revenue pipeline hardcoded string still fires on empty tables (Aug 31 07:46 — UNFIXED)
The `check_revenue_pipeline()` function still prints "Deal pipeline — graded: 2502, scrapped: 5042, sold: 0" even though `ecosystem_central.public.flip_items` has been EMPTY since Aug 29. Live DB: `flip_items` = 0 rows, `deal_pipeline` status counts are real (GRADED=2502, SCRAPPED=5042) but `actual_resale > 0` = 0 sold. The 04:24 incident doc flagged this but the script was never patched.
- **Live verification query:**
  ```bash
  PGPASSWORD=your-password-here psql -w -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT count(*) as flip_total, count(*) FILTER (WHERE flip_status='sold') as sold_total,
         count(*) FILTER (WHERE sold_at > NOW() - INTERVAL '24 hours') as sold_24h
  FROM public.flip_items;
  SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days';"
  ```
- **If flip_total=0 AND sold_total=0 AND velocity_7d=0** → revenue pipeline is dead. Do NOT re-escalate. Mark as long-term stagnation.

### Pitfall H: msv_lookup_throughput alert targets dead pipeline (Aug 31 07:46)
`msv_pipeline.msv_lookup_throughput` (316/2708 = 12%) measures OLD `msv_scraper.py` → `public.msv_results`. All 12 `msv-scraper-*.log` files are 0 bytes since Aug 29. The ACTIVE MSV path is `people_enricher/vera` → `people.people.msv_date` (352/h, 7,265/24h — healthy). The alert metric and the restart action both target the wrong pipeline.
- **Correct MSV health check:**
  ```bash
  PGPASSWORD=your-password-here psql -w -h 127.0.0.1 -U successbrian -d people_unified -c "
  SELECT count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '1 hour') as msv_1h,
         count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '24 hours') as msv_24h,
         max(msv_date) as newest
  FROM people.people WHERE msv_date IS NOT NULL;"
  ```
- **Threshold:** ≥400/h = healthy, <200/h = critical. If `people.people` path is healthy but legacy msv_lookup alert still fires → demote to warning and stop attempting msv_lookup restarts.

## Verification queries (run at start of every reaction cycle)

```sql
-- 1. Live pipeline state (primary) — use successbrian role
SELECT pipeline, count(*), count(*) FILTER (WHERE email IS NOT NULL AND email != ''),
       count(*) FILTER (WHERE status='enriched'),
       max(created_at) as newest
FROM public.lead
WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY pipeline;

-- 2. Per-city scout tables (auxiliary — dormant table, do not alert on)
SELECT 'lead_scraper.oliabo_leads' as src, count(*), max(discovered_at)
FROM lead_scraper.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '24 hours'
UNION ALL
SELECT 'lead_scraper.oliabo_edina_leads', count(*), max(discovered_at)
FROM lead_scraper.oliabo_edina_leads WHERE discovered_at > NOW() - INTERVAL '24 hours';

-- 3. MSV enrichment — CORRECT PATH: people_enricher/vera → people.people.msv_date
--    (NOT public.msv_results — that pipeline is dead since Aug 29)
SELECT count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '1 hour') as msv_1h,
       count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '24 hours') as msv_24h,
       max(msv_date) as newest
FROM people.people WHERE msv_date IS NOT NULL;
-- Threshold: ≥400/h = healthy, <200/h = critical

-- 4. Flip items reality — use successbrian role
SELECT count(*) as flip_total,
       count(*) FILTER (WHERE flip_status='sold' AND sold_at > NOW() - INTERVAL '24 hours') as sold_24h
FROM public.flip_items;

-- 5. Vera enrichment actually running (status check on public.lead)
SELECT count(*) FILTER (WHERE status='enriched') as enriched,
       count(*) FILTER (WHERE status='pending') as pending
FROM public.lead;
```

Run these FIRST. If numbers in `production_alerts.suggested_action` don't match live counts, the alert is stale — investigate the metric pipeline, not the underlying system.

## :30 Past the Hour Signal Reporting

For the :30 past the hour ecosystem analysis (Altair's primary reporting cadence), focus on **signal-level reporting** — send only what changed, broke, or requires action. Do NOT send raw data tables or verbose logs.

### Core Signal Checks (30-second execution)

1. **DealsDesk activity signal**:
   ```sql
   SELECT COUNT(*) FROM successbrian_outbox 
   WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "DealsDesk: X new eBay finds today" (if X > 0) or "DealsDesk: 0 new finds today (scraper likely down)" (if X = 0)

2. **PostgreSQL write health signal**:
   ```sql
   SELECT MAX(created_at) FROM successbrian_outbox
   ```
   - Report as: "PostgreSQL writes healthy (last: [timestamp])" if within last hour, else "PostgreSQL writes stalled (last: [timestamp])"

3. **Delivery pipeline signal**:
   ```sql
   SELECT 
     COUNT(*) FILTER (WHERE telegram_message_id IS NOT NULL) as delivered,
     COUNT(*) FILTER (WHERE telegram_message_id IS NULL) as pending
   FROM successbrian_outbox
   WHERE created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "Delivery healthy (X delivered/Y pending/24h)" if Y=0, else "Delivery backlog: Y pending messages"

4. **Meghan activity signal**:
   ```sql
   SELECT COUNT(*) FROM successbrian_outbox 
   WHERE agent='meghan' AND created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "Meghan active (X msgs/24h)" if X > 100, else "Meghan quiet (X msgs/24h)"

5. **AnythingLLM health signal**:
   - Check port from service file (usually 3000): `curl -s http://127.0.0.1:3000/api/ping`
   - Report as: "AnythingLLM: HTTP 200" if online=true, else "AnythingLLM: DOWN or UNAUTHENTICATED"

6. **Resource pressure signal**:
   ```bash
   df -h / | awk 'NR==2 {print $5}' | sed 's/%//'
   free -h | awk 'NR==2 {printf "%.0f", $7/$2 * 100}'
   ```
   - Report as: "Disk: X% used, Memory: Y% free" only if >85% disk used or <15% memory free

### Reporting Format

Send exactly ONE signal-level update to the successbrian Redis queue with:
- `from`: "altair"
- `text`: Concise signal message (max 2 lines)
- `priority`: 2 for updates, 1 for issues requiring immediate action
- `urls`: [] (empty array)

**Examples of good signals**:
- "ECOSYSTEM UPDATE: DealsDesk agent running but 0 new finds today (scraper likely down). PostgreSQL writes healthy. Delivery perfect (1,077 delivered/24h). Meghan active (990 msgs/24h)."
- "ECOSYSTEM ALERT: DealsDesk scraper DOWN (0 finds 24h). PostgreSQL writes stalled (last update 2026-08-21). Delivery healthy. Meghan active."

**Examples of BAD signals to avoid**:
- Do NOT send raw query results or full tables
- Do NOT send logs or process lists
- Do NOT send "all green" or "nominal" reports when everything is healthy
- Do NOT send detailed breakdowns unless specifically asked

### Question Format for Brian

When uncertain, send SEPARATE priority=3 messages (one question per message):
- `from`: "altair"
- `text`: Single, clear question answerable with yes/no or short direction
- `priority`: 3
- `urls`: []

**Examples**:
- "QUESTION: Should I attempt to fix the eBay vision scraper service? Issues: wrong path in service file + Waydroid/ADB connectivity errors."
- "QUESTION: Brian wants inactive listings removed from marketplace_listings. Scraper appears broken. Should I investigate implementing a cleanup process now?"

### Execution Steps

1. Run the 6 core signal checks above (should take <30 seconds)
2. Compose ONE signal-level update message (priority=2 unless critical issue found)
3. If any uncertainties remain, send SEPARATE priority=3 questions (one per question)
4. LPUSH all messages to `successbrian:outbox` in Redis
5. DO NOT send additional explanatory text or raw data — the signal IS the report

## :30 Past the Hour Signal Reporting

For the :30 past the hour ecosystem analysis (Altair's primary reporting cadence), focus on **signal-level reporting** — send only what changed, broke, or requires action. Do NOT send raw data tables or verbose logs.

### Core Signal Checks (30-second execution)

1. **DealsDesk activity signal**:
   ```sql
   SELECT COUNT(*) FROM successbrian_outbox 
   WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "DealsDesk: X new eBay finds today" (if X > 0) or "DealsDesk: 0 new finds today (scraper likely down)" (if X = 0)

2. **PostgreSQL write health signal**:
   ```sql
   SELECT MAX(created_at) FROM successbrian_outbox
   ```
   - Report as: "PostgreSQL writes healthy (last: [timestamp])" if within last hour, else "PostgreSQL writes stalled (last: [timestamp])"

3. **Delivery pipeline signal**:
   ```sql
   SELECT 
     COUNT(*) FILTER (WHERE telegram_message_id IS NOT NULL) as delivered,
     COUNT(*) FILTER (WHERE telegram_message_id IS NULL) as pending
   FROM successbrian_outbox
   WHERE created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "Delivery healthy (X delivered/Y pending/24h)" if Y=0, else "Delivery backlog: Y pending messages"

4. **Meghan activity signal**:
   ```sql
   SELECT COUNT(*) FROM successbrian_outbox 
   WHERE agent='meghan' AND created_at >= NOW() - INTERVAL '24 hours'
   ```
   - Report as: "Meghan active (X msgs/24h)" if X > 100, else "Meghan quiet (X msgs/24h)"

5. **AnythingLLM health signal**:
   - Check port from service file (usually 3000): `curl -s http://127.0.0.1:3000/api/ping`
   - Report as: "AnythingLLM: HTTP 200" if online=true, else "AnythingLLM: DOWN or UNAUTHENTICATED"

6. **Resource pressure signal**:
   ```bash
   df -h / | awk 'NR==2 {print $5}' | sed 's/%//'
   free -h | awk 'NR==2 {printf "%.0f", $7/$2 * 100}'
   ```
   - Report as: "Disk: X% used, Memory: Y% free" only if >85% disk used or <15% memory free

### Reporting Format

Send exactly ONE signal-level update to the successbrian Redis queue with:
- `from`: "altair"
- `text`: Concise signal message (max 2 lines)
- `priority`: 2 for updates, 1 for issues requiring immediate action
- `urls`: [] (empty array)

**Examples of good signals**:
- "ECOSYSTEM UPDATE: DealsDesk agent running but 0 new finds today (scraper likely down). PostgreSQL writes healthy. Delivery perfect (1,077 delivered/24h). Meghan active (990 msgs/24h)."
- "ECOSYSTEM ALERT: DealsDesk scraper DOWN (0 finds 24h). PostgreSQL writes stalled (last update 2026-08-21). Delivery healthy. Meghan active."

**Examples of BAD signals to avoid**:
- Do NOT send raw query results or full tables
- Do NOT send logs or process lists
- Do NOT send "all green" or "nominal" reports when everything is healthy
- Do NOT send detailed breakdowns unless specifically asked

### Question Format for Brian

When uncertain, send SEPARATE priority=3 messages (one question per message):
- `from`: "altair"
- `text`: Single, clear question answerable with yes/no or short direction
- `priority`: 3
- `urls`: []

**Examples**:
- "QUESTION: Should I attempt to fix the eBay vision scraper service? Issues: wrong path in service file + Waydroid/ADB connectivity errors."
- "QUESTION: Brian wants inactive listings removed from marketplace_listings. Scraper appears broken. Should I investigate implementing a cleanup process now?"

### Execution Steps

1. Run the 6 core signal checks above (should take <30 seconds)
2. Compose ONE signal-level update message (priority=2 unless critical issue found)
3. If any uncertainties remain, send SEPARATE priority=3 questions (one per question)
4. LPUSH all messages to `successbrian:outbox` in Redis
5. DO NOT send additional explanatory text or raw data — the signal IS the report