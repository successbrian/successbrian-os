---
name: dealsdesk-pipeline-monitoring
description: "Restart gateway on DealsDesk pipeline stall. Includes Redis delivery pipeline reference."
trigger: "DealsDesk pipeline shows no new entries for >4h or grader cron idle."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

**Steps**
   - Verify REDIS_PASS is set in /home/dealsdesk/.env and that the agent can connect to Redis (redis-cli ping). If missing, add it and restart dealsdesk-agent.
0. **Verify DealsDesk alert bridge is operational** — Check that 4hr_sweep.py is scheduled and writing to correct outbox table:
   - Check cron schedule: `ls -la /etc/cron.d/ | grep 4hr` (should see dealsdesk-4hr-sweep)
   - Verify script writes to public.successbrian_outbox: `grep -A2 "INSERT INTO public.successbrian_outbox" /home/dealsdesk/scripts/4hr_sweep.py`
   - If missing or incorrect, apply fix: 
     * Patch 4hr_sweep.py insert_alert() function to write to public.successbrian_outbox
     * Add cron job: `0 */4 * * * root /usr/bin/python3 /home/dealsdesk/scripts/4hr_sweep.py >> /var/log/dealsdesk/4hr_sweep.log 2>&1`
1. **Check DealsDesk agent output** — Query `ecosystem_central.public.successbrian_outbox` for agent='dealsdesk': 
   - COUNT in last 24h: `SELECT COUNT(*) WHERE created_at >= NOW() - INTERVAL '24 hours'`
   - If 0, pipeline is stalled at output stage (agent not sending messages)
   - If >0 but significantly lower than marketplace_listings count (e.g., <5% of listings stored), investigate alerting logic:
     * Check if agent is filtering out all listings due to priority/scoring thresholds
     * Verify agent is not stuck in hrtimer_nanosleep state (see DeepSeek/429 stalls below)
     * Confirm agent is actually evaluating listings for alerts (check logs for "Snipe:" or "Deals:" messages)
   - Check last telegram_message_id: `SELECT MAX(telegram_message_id) WHERE agent='dealsdesk'`
   - Note: meghan-alpha is the active agent variant (see MEMORY.md)
1. Check marketplace_listings count in last 24h to confirm scraper active.
2. Check deal_pipeline for recent entries (MAX created_at, status breakdown).
3. Query system_operations_log for grader cron status.
4. **Check deals-api.service health** — if crash-looping (high restart counter), find stale process on port 5050: `ss -tlnp | grep 5050` → `sudo kill -9 <PID>` → `sudo systemctl restart deals-api.service`.
5. **If pipeline wedge >4h with active scraper**: Run `cd /home/dealsdesk/scripts && python3 data_ingestion_bridge.py` to ingest marketplace_listings → deal_pipeline (DISCOVERED). On 2026-08-29, this condition was met: marketplace_listings had 2,482 new in 6h (last 09:58) but deal_pipeline had 47 rows with last updated_at Aug 1 (28 days stale). Run the bridge BEFORE restarting the gateway — the data is flowing, just not being indexed into the pipeline tables.
6. **Verify daily_runner cron exists** in `/etc/cron.d/sbos-script-runners` (0 8 * * * root /usr/bin/python3 /home/dealsdesk/scripts/daily_runner.py). On 2026-08-29, this file was absent — the system crontab was reinstalled EMPTY on Aug 26, which wiped both daily_runner AND the 7 eBay scraper entries. The 7 eBay scrapers were found to be placeholder stubs (logged "scraper completed (placeholder)" with zero data) and were DISABLED in the system crontab. The daily_runner needs to be re-added to `/etc/cron.d/sbos-script-runners` or the system crontab.
7. **Check deal_hunter.py health** — if seeing HTTP 429 errors in `/home/dealsdesk/logs/deal_hunter.log`, add exponential backoff retry logic to the `search()` function (3 retries: 5s, 15s, 45s) as patched on 2026-08-29. Verify eBay API credentials in the script (lines 22-23) and DB connection settings (lines 24-27) are correct.
   
   **If process is exiting on HTTP 429** (look for `EXIT: 1` followed by timestamp in logs):
   - The script may not have adequate retry/backoff handling
   - Consider adding process supervision (systemd service or cron with restart logic)
   - Implement circuit breaker pattern: pause scraping for 15-30 minutes after 3 consecutive 429 errors
   - Verify the fix from references/2026-08-29-deal-hunter-http429-fix.md is properly applied

**If process shows "eBay DAILY QUOTA EXHAUSTED (errorId 2001)"** (hard quota limit, not rate limiting):
   - This is a daily cap that resets at midnight UTC (see logs for reset time)
   - No amount of retrying or backoff will help - must wait for quota reset
   - Consider adding alternative sources (Craigslist, etc.) or verifying other scrapers are still active
   - Check last successful run timestamp in logs to estimate time since exhaustion
8. If grader idle >2h, **first determine the cause** before acting. "Graded 0 items" has THREE causes — distinguish before acting:
   - **Queue caught up** (most common): 24/7 agent already processed everything. Check `SELECT COUNT(*) FROM grading_queue WHERE status = 'pending'`. If 0, queue is empty.
   - **Sourcing rate-limited**: eBay API 429 or quota exhaustion. Check marketplace_listings for recent writes.
   - **Commit timing race** (Sep 18 2026): grader returns 0 even though pending items exist in queue — item not fully committed on that execution pass. Re-run within the same minute. See `deal-desk-operations` > "Infra Grader Timing Race" and `references/infra-grader-timing-race-2026-09-18.md`.
   Do NOT restart the gateway unless the grader's own SearXNG dependency (port 8891) is down. The grader uses SearXNG, not eBay API — if SearXNG is healthy, the grader will process any pending items. See `references/grader-idle-diagnostic-aug30.md` for the full diagnostic flow.
9. Verify new pipeline entries appear after next cycle.
**Pitfalls**
- Do not restart gateway if scraper is down; check API health first.
- **If scraper is active but gateway shows rate limiting**: Verify both services are running — `dealsdesk-agent.service` (gateway) may be rate-limited by eBay API while `deals-api.service` (deal_api.py) continues to feed marketplace_listings. Restart gateway only if it's unresponsive, not solely for API rate limits.
- Avoid frequent restarts; wait at least 30min between attempts.
- **Stale process on port 5050 is common cause of crash-loop** — deals-api.py hardcodes port 5050; a ghost python3 deal_api.py process from manual runs or failed restarts will block systemd.
- **AnythingLLM runs on port 3000** (not 3001/3030/8091) — Meghan uses `http://127.0.0.1:3000/api/v1`; verify with `curl -s http://127.0.0.1:8089/health`. Port 3001 was a stale config (now returns connection refused). If the API returns `{"error":"No valid api key found."}`, the service is UP but unauthenticated — do NOT restart, ask Brian to provision the key.
- **daily_runner cron wiped Aug 26** — always verify it's in `/etc/cron.d/sbos-script-runners` after any crontab reinstall. On Aug 29, the system crontab was reinstalled EMPTY on Aug 26, wiping daily_runner AND the 7 eBay scraper entries. The eBay scrapers were confirmed as placeholder stubs (zero data output). When the system crontab is wiped, check BOTH the Hermes profile jobs.json AND the system crontab — a `.cron` file existing in the profile cron directory does NOT guarantee it's registered anywhere.
- **Zombie Hermes gateway processes** — processes like `hermes_cli.main gateway run --replace` from previous dates (e.g., Aug29) can accumulate as zombies, consuming resources. Kill them with `kill -9 <PID>` and investigate why they are not exiting (check gateway startup scripts).
- **DealsDesk off-peak timing ≠ stall** — At night (e.g., 1:30 AM CDT), DealsDesk may show 0 outbox messages for hours while marketplace_listings also stops. This is normal off-peak behavior; next cron is typically at 04:00. Sep 16 2026: DealsDesk had 13 outbox msgs/24h (2 today), last at 00:00, next run 04:00 — within normal range. Check the cron schedule before restarting processes during off-peak windows.
- **MSV scrapers running ≠ pipeline healthy** — Spotchecks show emails produced (550/day) but `new_people`/`relatives` stuck at 0. The enrichment feeder from emails → people is the silent failure. Always check `altair.msv_spotchecks` for `zero_write_metrics: ["new_people", "relatives"]` before declaring MSV healthy.
- **DealsDesk quality threshold**: If good_pct (STEAL+GREAT+EXCELLENT+GOOD / total) drops below 45% in 24h, alert — filter/grading needs tightening. Current 46.8% is borderline.
- **Outbox activity ≠ pipeline health (Re-Broadcast trap)** — See references/outbox-vs-pipeline-staleness.md. High outbox volume can be re-broadcasts of stale listings, not new deals. Always cross-check: `SELECT source_platform, COUNT(*), MAX(created_at) FROM deal_pipeline`. If outbox count is high but deal_pipeline MAX(created_at) is stale, the scraper found nothing new. Sep 17 2026: 14 outbox entries but 0 new eBay entries in 24h (last Sep 14) — pipeline was stalled.
- **eBay 429 backoff sleep stall (Sep 5 2026)** — Agent process shows `hrtimer_nanosleep` in `ps -o wchan`, produces ZERO logs, zero output for hours. Different from quota exhaustion (errorId 2001) which logs "quota exhausted". Fix: `kill <PID>` and restart agent. Quota exhaustion = wait for midnight UTC; backoff sleep = restart required.

- **Typo sniper eBay 429 rate-limit stall (Sep 11 2026)** — The `ebay_api_typo_sniper_v3.py` script (not just `dl360_snipe_alerts`) can hit the same eBay Browse API 429 wall. All 64 queries in the batch fail with `Rate limited (429), waiting 58.5s before retry` logs, exhausting 3 retries per query. Result: marketplace_listings stops receiving new writes for 4+ hours (gap detected via `SELECT MAX(created_at) FROM marketplace_listings` returning >4h stale). Fix: The process stays running but produces zero output. Same treatment as dl360_snipe 429 — either wait for API rate-limit cooldown (~15min) or `kill -9 <PID>` and restart.
- **eBay 401/429 composite failure (Sep 12 2026)** — When BOTH 401 (errorId 1001, OAuth domain) AND 429 appear in the same scrape session, root cause is NOT credential revocation. It is daily quota exhaustion (errorId 2001) combined with the 2-hour OAuth token expiring during extended retry cycles. CRITICAL: always test credentials LIVE first — `curl POST /identity/v1/oauth2/token` returning 200 = credentials valid, no action at developer.ebay.com. The 401 is downstream symptom of quota-driven retries exhausting token lifetime. Full evidence: `/home/successbrian/dealsdesk-ebay-401-research.md`. See `references/ebay-401-composite-diagnostic.md`.
- **eBay quota is a PLANNED DAILY CONSTRAINT (Brian confirmed Sep 4 2026)** — See `references/ebay-quota-constraint.md`. When errorId 2001 appears: wait for 00:00 PT reset, use PicClick + Playwright as fallback during 12h post-quota window. Do NOT restart gateway. Do NOT treat as a failure. This is now codified in `api-rate-limit-backoff` skill as well.

## References
- `references/2026-09-12-ebay-oauth-401-diagnostic.md` — Full diagnostic for eBay 401 credential revocation (Sep 12 2026). Root cause: revoked developer credentials (not code). Documents credential locations, code references, and permanent fix plan.
- `references/ebay-401-composite-diagnostic.md` — CORRECTED diagnostic: eBay 401/429 composite = quota exhaustion + token expiry, NOT credential revocation. See `/home/successbrian/dealsdesk-ebay-401-research.md` for full live test evidence.

## eBay 401/429 Composite Failure — Corrected Diagnosis (Sep 12 2026)

## eBay 401/429 Composite Failure — Corrected Diagnosis (Sep 12 2026)

**IMPORTANT CORRECTION**: The original Sep 11 diagnosis (listed above as deprecated) was WRONG. Testing proved the credentials are NOT revoked — they produce valid OAuth2 tokens live. The real root cause is **eBay daily quota exhaustion (errorId 2001) combined with OAuth token expiry (2-hour lifetime)**.

### What Actually Happens
1. Scrapers start after quota reset (00:00 PDT), burn through daily cap in ~8-12 hours
2. Extended 429 retries (3 retries x 64 queries x 60-90s each) take 3+ hours wall-clock
3. The 2-hour OAuth token expires mid-retry-cycle
4. Post-expiry requests return 401 (NOT 429) — different error, looks like auth failure
5. All 64 queries fail: early ones 429, late ones 401

### Live Test Recipe (VERIFIED Sep 12 19:15 CDT)
```bash
# Step 1: Get token (proves credentials work)
curl -s -X POST "https://api.ebay.com/identity/v1/oauth2/token" \
  -H "Authorization: Basic $(echo -n 'CLIENT_ID:CLIENT_SECRET' | base64 -w0)" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&scope=https://api.ebay.com/oauth/api_scope"
# -> HTTP 200, valid Application Access Token

# Step 2: Test Browse API with fresh token
curl -s -H "Authorization: Bearer <TOKEN>" "https://api.ebay.com/buy/browse/v1/item_summary/search?q=test&limit=1"
# -> HTTP 429 (NOT 401!) — confirms quota, not auth
```

### Key Pitfall
- **401 can go undetected for DAYS** when masked by concurrent 429 quota exhaustion
- **ErrorId 1001 + domain "OAuth"** in logs does NOT mean credential revocation when quota is also hit
- **Always test credentials LIVE** before diagnosing revocation — curl POST /identity/v1/oauth2/token returning 200 proves credentials are fine

### Correct Response When 401+429 Both Present
1. Test credentials live (Step 1 above) - if 200, credentials are fine
2. Check for errorId 2001 on Browse API - confirms quota, not auth
3. Wait for quota reset (00:00 PDT)
4. Restart crashed scrapers (deal_hunter, typo_sniper)
5. Consider token refresh logic for long-running scrapers (refresh at ~1hr mark)
6. Schedule eBay scrapers for 00:00-12:00 PDT window per SBOS daily cycle

### Permanent Fixes (Priority Order)
1. **Restart crashed scrapers** after quota reset (manual for now)
2. **Token refresh in typo_sniper**: add refresh at ~1hr mark (2hr token, 3+hr run)
3. **Daily scheduler**: cron all eBay scrapers at 00:05 PDT (5min after quota reset)
4. **401 vs 429 alert differentiation**: separate alerting for auth vs rate limit
5. **Playwright web scraper fallback**: integrate /home/dealsdesk/test_playwright_ebay.py as quota fallback

### Price Sweep Background Pattern (Sep 16 2026)
**PRICE SWEEP TIMES OUT AT 120s FOREGROUND.** `price_historian_sweep.py` always needs background launch:
```bash
python3 /home/dealsdesk/scripts/price_historian_sweep.py >> /home/dealsdesk/logs/price-historian-sweep.log 2>&1 &
echo "PID=$!"
# Poll: ps -p $! -o pid,etime,state,command
```
See `scripts/price-sweep-bg.sh` for the copy-pasteable launcher.

### Deprecated (WRONG) Diagnosis
The previous diagnosis claiming credential revocation was tested and disproven at 19:15 CDT Sep 12. Credentials are valid and working. DO NOT regenerate keys at developer.ebay.com based on the old theory.


- **DeepSeek balance monitor crash on null balance** — `deepseek_balance_monitor.py` crashes with `TypeError: unsupported format string passed to NoneType.__format__` (line 403) when balance is null or negative. Also logs "No DeepSeek API keys found across fleet (all migrated?)". **FIX APPLIED (Sep 16 01:30 CDT):** Line 403 now uses `bal_str` with None check (`f"${bal_str:.2f}" if bal is not None else "unknown"`). Monitor runs cleanly. Verify balance at platform.deepseek.com/account. Linked to dealsdesk_issues #10 and #14. NOTE: When running :30 analysis as cron, `execute_code` is blocked and inline JSON/emoji commands get security-flagged — use a Python script file instead (see `ecosystem-monitoring` > `references/cron-mode-push-pattern.md`).

- **4-hour pipeline gap detection via MAX(created_at)** — When diagnosing a DealsDesk pipeline stall, compare `SELECT MAX(created_at) FROM marketplace_listings` against NOW(). If the gap exceeds 4 hours AND marketplace_listings has recent writes (<1h), the bottleneck is at the DB→outbox→Telegram relay (not the source). If marketplace_listings is also stale (>4h gap), the scraper itself is rate-limited or stalled — check for 429/quota exhaustion in scanner logs at `/tmp/typo_sniper_output.log`.

- **PostgreSQL peer authentication workaround (Sep 11 2026)** — When running health-check queries as the `altair` user and hitting `FATAL: Peer authentication failed for user "postgres"`, use sudo to run psql as the postgres OS role: `sudo -u postgres psql -d ecosystem_central -t -c "..."`. This works for all monitoring tables without requiring a dedicated DB user. The `marketplace_listings` table lives in `ecosystem_central.public` (NOT `leads_db` or `people_unified`).
- **Schema ownership + DDL (Sep 14 2026)** — the `dealsdesk` schema in `ecosystem_central` is OWNED BY `postgres`; the `successbrian` user has DML (SELECT/INSERT/UPDATE) but NOT CREATE. To add a table/index to `dealsdesk`, run `sudo -u postgres psql -d ecosystem_central`, then `GRANT SELECT,INSERT,UPDATE ON dealsdesk.<t> TO successbrian,dealsdesk,altair` plus `GRANT USAGE,SELECT ON SEQUENCE dealsdesk.<t>_id_seq TO successbrian,dealsdesk,altair`. The `successbrian_os` schema is also owned by `postgres`; the `altair` schema is owned by `ecosystem_admin`.
- **Cron peer-auth (Sep 14 2026)** — a script that connects via unix socket as `successbrian` (peer auth) MUST run under the `successbrian` cron user; a `root` cron entry fails with `FATAL: Peer authentication failed for user "successbrian"`. Log such jobs to `/home/dealsdesk/logs/` (successbrian-writable), NOT `/var/log/sbos/` (root-only). Root-run scripts that need DB write use the `sudo -u postgres psql` subprocess pattern (see `ai_inference_deal_hunter.py` `run_psql` helper).

## References
- `references/2026-09-12-ebay-oauth-401-diagnostic.md` — Full diagnostic for eBay 401 credential revocation (Sep 12 2026). Root cause: revoked developer credentials (not code). Documents credential locations, code references, and permanent fix plan.

## References
- `references/2026-09-12-ebay-oauth-401-diagnostic.md` — Full diagnostic for eBay 401 credential revocation (Sep 12 2026). Documents that root cause is revoked developer credentials (not code), credential locations, and permanent fix plan.

- **DeepSeek balance check returns negative value (not DEPROVISIONED)** — In some configurations, `check-deepseek-balance.sh` may return a numeric balance (e.g., `-$0.35`) instead of `DEEPSEEK_STATUS=DEPROVISIONED`. Both are hard stops for enrichment. When in doubt, verify live at platform.deepseek.com/account — balance is the source of truth.

## Planned Daily Constraint: eBay Quota Burn Cycle (Sep 4 2026)

The eBay Browse API daily quota is exhausted predictably within the first ~12 hours of each day
(quota resets at 00:00 Pacific). This is NOT a failure — it is a planned constraint that the
ecosystem must design around:

## DeepSeek-Induced Stall Diagnosis (Sep 5 2026)
See references/2026-09-05-dealsdesk-deepseek-stall.md for diagnosis of DealsDesk agent appearing
running but stalled in hrtime_nanosleep state due to DeepSeek balance negative (-$0.35), causing
LLM-dependent processing to fail while zero-model-cost eBay scanning continues.

## eBay 429 Backoff Sleep Stall (Sep 5 2026 — 16:50 CDT)
See references/2026-09-05-dealsdesk-ebay429-backoff-stall.md for diagnosis of DealsDesk agent stuck in
`hrtimer_nanosleep` after eBay 429/quota exhaustion — process "healthy but silent" for 16.5h.
**Detection**: `ps -p <PID> -o wchan` shows `hrtimer_nanosleep`. **Fix**: `kill <PID>` and restart agent.
**Distinction**: Quota exhaustion (errorId 2001) logs "quota exhausted" and is expected daily at ~12h PT;
backoff sleep produces NO logs and requires agent restart.

## eBay Quota Exhaustion Event (Sep 5 2026 — 20:53 UTC)
Agent correctly logged "eBay DAILY QUOTA EXHAUSTED (errorId 2001) — pausing all eBay searches until 2026-09-07T00:00:00+00:00 UTC (hard daily cap, backoff is pointless)" at 20:53 UTC.
- 34 eBay listings stored today (last at 20:00 UTC: HP 750W PSU @ $18.00)
- 0 new eBay finds for ~8 hours (20:00 to 04:00 UTC next check)
- Agent paused as designed until Sep 7 00:00 UTC (~19h remaining)
- **Planned constraint, NOT a failure** — per Ref:2026-09-04-ebay-quota-cycle

## Playwright Web Scraper Fallback (NEW — Sep 5 2026)
Test script exists at `/home/dealsdesk/test_playwright_ebay.py` (109 lines, headless Chromium via Playwright).
Extracts: itemId, title, price, bids, endTime, URL, condition from `li.s-item` cards.
Search URL pattern: `https://www.ebay.com/sch/i.html?_nkw={query}&_sop=12&LH_Auction=1&_ipg=60`
**Status**: Working prototype — not yet integrated into dealsdesk_agent.py as fallback.
**Decision point**: Brian to decide if web scraping should bypass API quota (Q1 pushed to queue).

## Load + Ollama CPU Pressure Pattern (Sep 5 2026)
- Load avg 44 on 16 cores (2.7× oversubscription), trending down from 64
- 2 llama-server processes @ 191% + 142% CPU = 333% total
- Matches ecosystem-triage "scream signature": llama-server count >= 2 @ 400%+ CPU → INFER bucket
- **Q2 pushed to queue**: throttle Ollama (--np 2→1) or cap PG connections?

### Two-Block Daily Cycle
| Block | Duration (PT) | Purpose |
|-------|--------------|---------|
| **Collection Phase** | 00:00 to 12:00 (post-reset) | Burn eBay API capacity on high-margin categories — servers, GPUs, enterprise gear |
| **Alternative Sourcing** | 12:00 to 00:00 (post-quota) | Craigslist, pallet liquidation, retail dumps, server recycling channels |

### Correct Response to Quota Exhaustion
- DO NOT treat quota exhaustion as a pipeline stall requiring gateway restarts.
- DO verify the scraper is rate-limited on eBay API (HTTP 429 or errorId 2001) — this confirms the quota burn is complete for the day, which is expected behavior.
- DO pivot the sourcing engine to alternative channels for the remaining 12 hours.
- DO use the "dead" 12 hours for deep analysis: what data do we have, what is missing, are servers being dumped somewhere, who has Gen 10 gear?

### Ref:2026-09-04-ebay-quota-cycle — Brian confirmed Sep 4 2026
User reframed quota exhaustion from "critical alert" to "planned daily constraint." The ecosystem
should see the 12-hour eBay API drought as an opportunity window, not a failure window. Planning
means scheduling alternative sourcing agents to run precisely during the 12:00 to 00:00 block,
maximizing total daily deal discovery across all channels.

## eBay Quota Chatter (Sep 12 2026)

eBay daily quota exhaustion (errorId 2001) generates FALSE critical alerts every day. These are NOT failures — they are planned constraints. Fix: `api-rate-limit-backoff` skill now codifies the quota-as-constraint pattern. When errorId 2001 appears in outbox/alert content: suppress the alert — it's the planned 12h API drought. Use PicClick + Playwright as fallback. See `references/ebay-quota-constraint.md` in `api-rate-limit-backoff`.

## Docker Container Management
10. **Check for missing Docker containers** — If a required service like AnythingLLM is not responding, check if the container exists: `docker ps -a --filter "name=anythingllm" --format "{{.Names}}"`. If missing or exited, rebuild: `cd /home/successbrian/anything-llm/docker && docker compose up -d --build`. Monitor logs until health endpoint responds.
11. **Monitor scraper process load** — High load average may be from MSV scraper Playwright/Firefox processes. Check with: `ps -ef | grep -E "playwright|ms-playwright|scraper" | grep -v grep | wc -l`. If >50 processes, verify this is expected (normal for active enrichment) or investigate throttling needs. Do not kill scraper processes unless confirmed stuck.

## Enhanced Process Monitoring Pitfalls
- **AnythingLLM container missing** — If the container is not found in `docker ps -a`, do not just restart the service; rebuild it with `docker compose up -d --build` in the anything-llm/docker directory. The build may take 5-10 minutes.
- **High load from scrapers is normal** — MSV scrapers intentionally run many parallel Playwright/Firefox instances (50-100+ processes) to maximize throughput. Load averages of 20-30 are typical during active enrichment cycles. Only investigate if load persists >1h with zero Redis queue activity.
- **Docker compose vs docker-compose** — Use `docker compose` (not `docker-compose`) for newer Docker versions. The command may fail if docker-compose plugin is not installed; fall back to `docker-compose` if needed.

### Live verification before treating an alert as an outage

When an alert references an endpoint, port, or service that may have moved, probe the live system before restarting anything or escalating:

1. Confirm the service/process is active.
2. Probe the documented current endpoint and capture the HTTP status/body without printing credentials.
3. Compare the live result with the alert's configured endpoint.
4. If the live endpoint is healthy and only the alert reference is stale, close the task as a false positive, append a short resolution note, and write a fresh monitoring row. Do not restart a healthy service.
5. Verify the task status and the new health row in PostgreSQL after the write.

For AnythingLLM, the known-current API is port `3000` (`/api/ping` should return HTTP 200 with `{"online":true}`); port `3001` is a stale reference. A stale port reference is not evidence of an outage.

### Redis question deduplication and delivery verification

Before pushing a new priority-3 question, search recent `successbrian_outbox` rows for the same pipeline, metric, and decision. If an unanswered question already exists, suppress the duplicate or reuse its existing reference. This prevents Brian from receiving repeated yes/no prompts for the same decision.

After `LPUSH`, verify delivery in two places:

- `successbrian_outbox`: the new row has a non-NULL `telegram_message_id`.
- `successbrian-svc` journal: the row's `msg_id` has a matching `Delivered` line.

A successful `LPUSH` only proves enqueueing, not Telegram delivery.

### Planned eBay quota exhaustion

When the agent logs `eBay DAILY QUOTA EXHAUSTED (errorId 2001)`, treat it as a planned constraint until the documented reset time. Do not restart the gateway or retry the API. Verify that the scanner is still active and check whether alternative sources are producing writes. If a web-scraper fallback or a new sourcing channel would change behavior, push one isolated priority-3 decision question rather than making the change silently.

## Redis Messaging for Status Updates and Questions
**Status Updates** — Push regular ecosystem health checks to Redis queue for Brian's Telegram delivery:
```python
import redis, json
r = redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True)
r.lpush('successbrian:outbox', json.dumps({
    "from":"altair",
    "text":"ECOSYSTEM: DealsDesk=[count]/24h ([total] total), Meghan=[count]/24h, successbrian-svc=[STATUS], AnythingLLM=[STATUS], Disk=[%] OK, Load=[avg] from [source]",
    "priority":2,
    "urls":[]
}))
```

**DealsDesk Agent Service Troubleshooting** — Added 2026-09-06 based on session learnings:
When checking DealsDesk pipeline health, always verify the agent service status first:
- Check service status: `systemctl status dealsdesk-agent.service`
- If seeing "Another instance is already running (PID XXXXX). Exiting." in logs:
  1. Identify the conflicting PID: `ps aux | grep -i dealsdesk_agent.py | grep -v grep`
  2. Kill the stale process: `kill -9 <PID>`
  3. Restart the service: `systemctl restart dealsdesk-agent.service`
  4. Verify it's running: `systemctl status dealsdesk-agent.service` (should show active/running)
  5. Check logs for startup confirmation: `journalctl -u dealsdesk-agent.service -n 5 --no-pager`


**IMPORTANT**: `successbrian:outbox` must be a Redis **LIST**, not a stream. Use `LPUSH` not `XADD`:\n```python\nr.lpush("successbrian:outbox", json.dumps({\n    "from":"altair",\n    "text":"...",\n    "priority":N,\n    "urls":[]\n}))\n```\nUsing `XADD` will break the delivery pipeline. If the key is accidentally a stream, convert it back to a list:\n```bash\n# Drain stream entries to list\nredis-cli -a 'RedisA2A2026SecurePass' -h 127.0.0.1 XREAD COUNT 100 STREAMS successbrian:outbox 0\n# Then use LPUSH to push entries back\n# OR simpler: delete the key and let the bridge repopulate it\nredis-cli -a 'RedisA2A2026SecurePass' -h 127.0.0.1 DEL successbrian:outbox\n```\n

**Questions for Brian** — Send individual questions as priority=3 messages so Brian can reply separately:
```python
# Example 1: Load investigation
r.lpush('successbrian:outbox', json.dumps({
    "from":"altair",
    "text":"QUESTION: Load [avg] from [process_count] [process_type] processes - expected or investigate throttling?",
    "priority":3,
    "urls":[]
}))
# Example 2: Rate checking
r.lpush('successbrian:outbox', json.dumps({
    "from":"altair",
    "text":"QUESTION: DealsDesk only [count] new eBay listing in 24h - normal or check monitor health?",
    "priority":3,
    "urls":[]
}))
```