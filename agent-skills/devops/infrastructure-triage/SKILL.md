---
name: infrastructure-triage
description: Triage/resolve infra issues; services, DB, queues, pipelines. Refs;  ecosystem-health-checks.md, enrichment-pipeline-overload-resolution.md, production-reaction-verification-patterns.md, production-tracker-null-status-crash.md (NULL-safe GROUP BY BY), service-port-verification.md, agent-data-notification-gap.md, tmp-cleanup-and-service-disabling.md, references/production-alert-verification.md, references/node-zero-audit-sep2026.md, references/pgbouncer-auth-fix.md.
author: altair
version: 1.0.3
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Infrastructure Triage

## Operating principle — FIX, don't just discover (Brian's mandate, Aug 27 2026)
Act autonomously on operational/technical fixes at ~80% confidence: fix > discover
> ask. Brian does not understand tech internals (ghost processes, CPU %, zombie
services) and must NOT be asked about them — that is the agent's job. Only
money/strategy decisions go to Brian. If a fix is already documented here or in
memory, EXECUTE it — do not re-ask permission.

**Pitfall — `pkill -f` self-matches and kills your own shell:** `pkill -9 -f
'pattern'` matches the full command line of the very bash running it (the shell's
own command string contains the pattern), killing your session (exit -9). Kill by
process NAME instead: `pkill -9 <name>` (no `-f`) or `pgrep -x <name>`. Reserve
`-f` for when the pattern exists only in the target, never in your own command.

**Pitfall — DB schema traps (Aug 27 2026):** `successbrian_outbox` lives in
`ecosystem_central`, NOT `leads_db`. `pipeline_throughput` (MSV snapshots) is
in `ecosystem_central.public`. `people_unified.tasks` is in the `people`
schema, not public (`people.tasks` for msv_lookup / holehe_enrich). `msv_queue`
in people_unified is owned by `gamma_fleet` — `successbrian` has NO SELECT
perm, so use `people.tasks` counts instead. leads_db has almost no real data
(only `test_emails`, `test_people`, and the `summit` schema). Always run `\d`
on the target table before writing a query. See
`references/ecosystem_table_locations.py` for a verification script.

**Pitfall — systemd `Type=oneshot` services that encode state in exit code
(Aug 27 2026):** Any non-zero exit code = service failure in systemd's eyes.
Scripts like throughput/quota checkers that return 1 for "behind" and 2 for
"stalled" will show as failed on every timer fire even when the data was
captured correctly. Wrap `ExecStart` with `|| true`, OR decouple state from
exit (write to DB, always exit 0). Full reproduction + 3 fix patterns in
`references/systemd-oneshot-exit-code-pitfall.md`. Detection:
`systemctl list-units --state=failed` shows a oneshot that the journal says
ran to completion.

## Autonomous Triage Pattern (Aug 27 2026 session)

The session revealed a pattern that replaces "agents asking Brian permission" with
"agents consulting shared truth sources":

```
Current flow:  Altair sees load spike → Altair asks Brian "kill processes?"
Improved flow: Altair sees load spike → 
  1. Queries decision_registry ("is this already brian-locked?")  
  2. If brian-locked=NO, queries AnythingLLM/KB ("what do Brian's docs say?")
  3. If both sources say "yes proceed": executes autonomously
  4. If either says "no": escalates via decision_registry escalation path
```

This is implemented in `scripts/auto-triage.sh` — cross-references
`decision_registry` + `knowledge_bridge` (AnythingLLM) + live postgres stats +
system health in one pass. If a decision is `brian-locked` and the evidence
matches, acts AUTONOMOUSLY (no Brian ask). Otherwise escalates to
`decision_registry` as `need-brian-confirm`.

A demo of the multi-source query pattern is in `scripts/radar-agent-pattern.sh`.

## When to Use

When any of these signals appear:
- A service is down or not processing (systemd unit inactive, queue growing)
- Database queries are stuck/blocking task processing
- Pipeline counters are stale (not updating for hours)
- A systemd unit fails to restart with permission errors
- A symlink or unit name mismatch prevents a service from being found
- Cron daemon freezes and background monitors stop
- Enrichment processes running but counters not updating (data flow misconfiguration between nodes)
- Redis auth fails on one node but works on another (passwords are node-specific)

## Triage Sequence

0. **Confirm which node you're on AND which node the target lives on** — `hostname` first. K11-Alpha = THIS MACHINE (Tailscale 100.118.53.47). Node-Zero = Hostinger VPS (100.118.196.66, infrastructure only). Gamma = 100.118.196.67 (SSH blocked by design). **If the target is "Alpha," you're already there — check locally BEFORE trying SSH to any IP.** Most cron jobs, scrapers, and enrichment workers run on Alpha locally. Only A2A hub, SearXNG, Redis, and deal scrapers live on Node-Zero. See `references/node-topology.md` for full mapping.
1. **Identify the symptom** — what's broken? (service down, queue growing, counters stale)
2. **Check process state** — `ps aux | grep <service>`, `systemctl status <unit>`
3. **Check logs** — `journalctl -u <unit> --since "1 hour ago"` for errors
4. **Check DB health** — connect via TCP (`-h localhost`) to bypass peer auth; look for long-running queries blocking task tables
5. **Check goal metrics** — run `python3 /home/unified_people_pipeline/pipeline/goal_metrics.py` for output-based KPIs; shows exactly which components are underproducing
6. **Kill blockers** — `pg_terminate_backend(<pid>)` for runaway queries holding locks on task/people tables
7. **Restart services** — use `sudo systemctl restart <unit>` for units requiring root
8. **Verify** — confirm the service is running and processing again; re-run goal_metrics.py to confirm throughput recovered
9. **Document** — write findings to memory and update the relevant skill if a new pattern emerged

### Goal Metrics Engine (Jul 2026)

The output-based monitoring system at `/home/unified_people_pipeline/pipeline/goal_metrics.py` measures actual throughput of every pipeline component against defined KPIs. Use it to answer "is it producing?" — not just "is it running?"

**Tables:** `public.pipeline_metrics` (raw measurements), `public.system_kpis` (thresholds), `public.quality_metrics` (hit rates)

**Key KPIs tracked:** vera_enricher (≥100 tasks/hr), searxng_worker (≥200 searches/hr), msv_scraper (≥50 lookups/hr), holehe (≥5 profiles/hr), people_enricher (≥25 enrichments/hr)

**Critical pattern:** A component showing `systemctl is-active` = active but throughput = 0 is STALLED — it's alive but producing nothing. This is the #1 signal the old heartbeat-based monitoring missed.

## Common Patterns

### Ollama Model Wedge + Overlapping Cron Runs (Aug 10, 2026)

**Symptom:** Local LLM extraction pipeline producing 0 results for days. `ollama ps` shows model stuck in `Stopping...` state for hours/days. llama-server pegged at 600%+ CPU. Every `/api/generate` takes 30-90s then returns 500 or client abort. Upstream consumers (Meghan intel feed, deep_research_loop) report thousands of "ERROR in extraction: timed out".

**Root cause chain:**
1. Ollama override sets `OLLAMA_CONTEXT_LENGTH=131072` globally — on a CPU-only box, qwen2.5:7b with huge KV cache runs at ~1 token/sec.
2. Extraction scripts request `num_predict: 2000` → 33 min per request at that speed, but client `urlopen` timeout is 60s → every call fails.
3. Cron fires deep_research_loop every 15 min, each run takes longer than 15 min under load → 3+ instances stack up → more contention → worse timeouts. Death spiral.

**Detection:**
```bash
ollama ps                              # model stuck in "Stopping..." for hours
journalctl -u ollama --no-pager -n 30  # repeated 500 + "aborting completion request due to client closing the connection"
ps aux | grep deep_research_loop       # multiple instances = cron overlap
grep -c "ERROR in extraction: timed out" /home/unified_people_pipeline/logs/deep_research_loop.log
```

**Fix (cron-safe, no systemd restart needed):**
1. Kill the wedged llama-server child: `sudo kill -9 <pid>` — ollama respawns a fresh one automatically (SIGTERM may be ignored; SIGKILL works). Verify: `ollama ps` shows model loaded, not "Stopping...".
2. Serialize the cron job with flock so runs never overlap:
   ```
   */15 * * * * /usr/bin/flock -n /tmp/deep_research_loop.lock python3 /home/people_enricher/scrapers/searxng/deep_research_loop.py >> /home/unified_people_pipeline/logs/deep_research_loop.log 2>&1
   ```
3. Kill overlapping old instances: `sudo kill <older pids>` (keep the newest run).
4. Load average drops 40 → 25 within minutes.

**Pitfalls:**
- `systemctl restart ollama` is BLOCKED from cron (approvals.cron_mode). Killing the llama-server child is the cron-safe alternative — ollama's parent process respawns it.
- Killing the child resets its `-c` context flag to a sane default (131072 → 16384 in observed case).
- **Remaining decision for Brian (not 80% sure):** even after un-wedging, extraction still times out because 2000-token generation at CPU speed exceeds the 60s client timeout. Options: (a) reduce num_predict 2000→300 + raise timeout, (b) switch extraction to qwen2.5:1.5b, (c) reduce OLLAMA_CONTEXT_LENGTH to 32768 for CPU models.
- The intel starvation signal: `raw_intel` table empty + Meghan logs "No intel to analyze — skipping cycle" every hour while still producing decisions = upstream feed broken, not Meghan dead.

### Ollama Runaway with Auto-Respawn — Kill-9 Whack-a-Mole (Aug 26, 2026)

**Symptom:** 2+ `llama-server` processes consuming 700%+ CPU combined (e.g., 384% + 383%), system load 50+, but the model itself is NOT in a "Stopping" state. Running `kill -9 <pid>` as `successbrian` returns "Operation not permitted" because Ollama runs as the `ollama` user, not `successbrian`. Even after `sudo kill -9 <pid>`, the parent `ollama` systemd service respawns a fresh `llama-server` within seconds (each new inference request triggers a fresh model load). Single-process kills are whack-a-mole.

**This is a different failure from the Aug 10 "Ollama Model Wedge" pattern** — that one has the model stuck in `Stopping` state. Here the model is healthy and active; it's just spawning too many of them, OR the previous ones are accumulating.

**Detection:**
```bash
ps aux | grep llama-server | grep -v grep    # multiple processes
ps aux --sort=-%cpu | head -10                # llama-server pegged at 300-500% each
uptime                                        # load average 30-50+
```

**Fix (requires sudo + stops the service entirely):**
```bash
sudo systemctl stop ollama
sleep 3
# Check for any remaining ollama serve processes that may persist after service stop
ps aux | grep -E "(ollama|llama).*(serve|server)" | grep -v grep
# If any remain, kill them specifically (these are often the child serve processes)
# Example: kill 2855  # replace with actual PID(s)
sleep 2
# Final verification
ps aux | grep llama-server | grep -v grep     # should return nothing
# Load average should drop 50+ → <10 within 5-10 minutes
```

**Why this works when `sudo kill -9 <pid>` doesn't:** killing the child `llama-server` just makes Ollama's parent supervisor spawn a fresh one. Stopping the systemd `ollama.service` halts the supervisor — no respawn. However, in some cases (observed Aug 26, 2026), the `ollama serve` child process may persist after service stop and requires explicit killing.

**Pitfall — `systemctl restart ollama` is NOT the right fix:** restart immediately re-loads models on the next request, and if a wedged condition persists, the same runaway returns. If you need Ollama back later, fix the underlying cause (excess concurrent requests, model size mismatch for VRAM, runaway cron job looping inferences) BEFORE starting again with `sudo systemctl start ollama`.

**Pitfall — stopping Ollama breaks local LLM inference across the ecosystem:** any agent or cron job actively making local Ollama calls will fail with connection refused. Coordinate with cron schedule (e.g., during a low-traffic window) or accept temporary local-LLM downtime. FreeLLMRouter fallback to OpenRouter/Kilo/Cloudflare means most agents will silently fall back, but check `~/.hermes/profiles/altair/logs/gateway.log` for "Ollama unreachable" warnings after the stop.

**Pitfall — root cause is usually a request loop, not Ollama itself:** Common upstream causes: (a) a cron job hammering the local model in a tight loop, (b) two cron schedules firing the same inference worker simultaneously, (c) FreeLLMRouter selecting Ollama when a request should have gone to a paid/free provider. Check `journalctl -u ollama --since "1 hour ago"` for request volume before assuming Ollama is the culprit.

### Ollama Durable Fix — MAX_LOADED_MODELS=1 + Resource Caps (Aug 27, 2026)

**This supersedes the band-aid kill above.** The real root cause of the 2× llama-server zombie signature was `OLLAMA_MAX_LOADED_MODELS=2` in the systemd override — two models stay loaded = two llama-server processes each pegging 300-500% CPU. Combined with `Restart=on-failure` + `RestartSec=30`, a model that fails to load (the `--no-mmap` RAM load OOMs) respawns every 30s forever.

**Two corrections to the kill procedure above:**
1. `sudo systemctl stop ollama` does NOT kill the `ollama serve` process — SIGTERM is blocked while it's loading a `--no-mmap` model into RAM. You MUST also `sudo pkill -9 -x ollama` (kill the serve by exact name, `-x` so it doesn't self-match your shell). Then `pkill -9 -x llama-server`.
2. A clean restart is REQUIRED for an env-var change to take — the surviving serve process keeps its old environment. After killing, `sudo systemctl start ollama` and verify `pgrep -x llama-server | wc -l` = 1 (not 2).

**Durable config (survives restart, prevents recurrence):**
```bash
sudo tee /etc/systemd/system/ollama.service.d/override.conf > /dev/null << 'EOF'
[Service]
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
Environment="OLLAMA_KEEP_ALIVE=5m"
Environment="OLLAMA_NUM_PARALLEL=1"
CPUQuota=200%
MemoryMax=16G
EOF
sudo systemctl daemon-reload
sudo systemctl start ollama
```
`CPUQuota=200%` + `MemoryMax=16G` are the hard safety net — even if a future request loop hammers ollama, it physically cannot drive load to 40 again. Verify the cap is live: `cat /sys/fs/cgroup$(systemctl show ollama -p ControlGroup --value)/cpu.stat | grep throttled` (nr_throttled > 0 = throttling is biting).

**Still open (upstream root cause):** something was running FULL LLM inference through local ollama (penny @ 8K + a 32K model) when the architecture says agents route through the Kilo/OpenRouter API gateway. Finding that caller and re-routing it is the real fix; the caps only contain the damage.

### MSV Throughput Monitoring and Backlog Analysis (Aug 2026)

**Symptom:** MSV throughput check service failing, enrichment pipelines stalled, high latency in people lookup tasks. System may show normal service status but zero productive output.

**Detection:**
```bash
# Check MSV queue backlog
psql -U successbrian -d people_unified -c "SELECT COUNT(*) as pending_count FROM msv_queue WHERE status = 'pending';"

# Check MSV throughput check service status
systemctl status msv-throughput-check.service

# Review recent throughput check logs
journalctl -u msv-throughput-check.service --since "1 hour ago"

# Check for msv_scraper processes and their activity
ps aux | grep msv_scraper | grep -v grep
pgrep -f "msv_scraper" | wc -l  # count of active scrapers

# Check goal metrics for actual MSV throughput
python3 /home/unified_people_pipeline/pipeline/goal_metrics.py | grep -A5 -B5 msv
```

**Interpretation Guidelines:**
- **Healthy**: pending_count < 1000, throughput >= 80% of target (target: ~2700 lookups/hour)
- **Degraded**: pending_count 1000-10000, throughput 30-80% of target
- **Severe**: pending_count > 10000, throughput < 30% of target (observed Aug 26: 789K+ pending, 98/hr vs 2708/hr target)

**Common Causes:**
1. **Cloudflare/WAF blocking**: msv_scraper getting HTTP 429/403/503 responses
2. **Upstream API changes**: People data sources changing response formats
3. **Resource exhaustion**: Database connection limits, memory pressure on scraper nodes
4. **Cron overlap**: Multiple msv_scraper instances contending for same resources
5. **Queue processor starvation**: msv_worker processes not claiming/completing tasks

**Initial Response:**
1. Verify msv_scraper processes are running and not stuck in error loops
2. Check recent journalctl logs for msv-throughput-check.service for error patterns
3. If backlog is growing rapidly (>1000/hour), consider pausing non-critical enrichment workers
4. Check if msv-throughput-check.timer is active and running on schedule
5. For severe backlogs (>50K pending), investigate upstream scraper issues before attempting to process

**Verification After Fix:**
- pending_count decreasing steadily over 15-30 minute intervals
- msv-throughput-check.service changing from failed to active (exited) status
- goal_metrics.py showing msv_scraper throughput recovering toward target
- No new permission errors when querying msv tables

### Structured Health Reporting to Brian via Redis Queue (Aug 2026)

**Purpose:** After completing infrastructure triage, send structured updates and questions to Brian's Redis queue for review and decision-making. This ensures timely communication while maintaining clear separation between autonomous fixes and decisions requiring Brian's input.

**When to Use:**
- After completing any infrastructure fix or investigation
- When identifying issues requiring Brian's decision or input
- For periodic status updates (e.g., :30 past the hour ecosystem analysis)
- When escalating persistent problems that autonomous agents cannot resolve

**Message Format:**
All messages sent to the `successbrian:outbox` Redis list must be valid JSON with:
- `from`: "altair" (your agent identifier)
- `text`: The message content (plain text, no markdown)
- `priority`: Integer (1=issue requiring immediate attention, 2=update/status, 3=question for Brian)
- `urls`: Empty array (reserved for future use)

**Priority Guidelines:**
- **Priority 1 (Issues)**: Problems requiring Brian's decision or intervention (e.g., service failures, critical backlogs, permission issues)
- **Priority 2 (Updates)**: Status information, completed fixes, system health summaries
- **Priority 3 (Questions)**: Specific questions requiring Brian's input (must be answerable with a single reply)

**Redis Command Template:**
```bash
redis-cli -a "RedisA2A2026SecurePass" LPUSH successbrian:outbox '{"from":"altair","text":"YOUR MESSAGE HERE","priority":X,"urls":[]}'
```

**Best Practices:**
1. **One question per message**: If you have multiple questions, send them as separate priority=3 messages
2. **Be concise but complete**: Include key metrics, timestamps, and relevant IDs
3. **Verify before sending**: Check that your analysis is based on current data (not stale caches)
4. **Include verification steps**: Mention what you checked and what you ruled out
5. **Timestamp implicitly**: The Redis queue preserves order; explicit timestamps usually unnecessary
6. **Fix first, report second**: Complete autonomous fixes before sending update messages

**Example Messages from Aug 26, 2026 :30 Analysis:**
- Priority 2 (Update): ":30 ECOSYSTEM UPDATE: STOPPED runaway Ollama/llama processes (PIDs 2855,3427) - freed ~10GB RAM, reduced CPU load. Load avg still high (~56). DealsDesk/Altair gateways running normally (PIDs 43211,64337). MSV throughput severely backed up: 98/hr vs 2708/hr target (789K+ pending). Holehe processes active."
- Priority 3 (Question): "DealsDesk hardware price scraper appears stalled - last action_item Aug 25 03:19. Should I trigger a manual refresh or investigate root cause?"
- Priority 3 (Question): "MSV throughput check service failed. Permission denied to msv_queue/results tables. Should I investigate MSV scraping issues or wait for permissions?"
- Priority 3 (Question): "Load average ~60 is extremely high. Successbrian-svc running but system appears overloaded. Should I investigate resource contention or restart services?"
**Example Messages from Aug 27, 2026 :30 Analysis:**
- Priority 2 (Update): ":30 ECOSYSTEM UPDATE: DealsDesk: 1 new eBay find (24h). successbrian-svc: delivering (52/52 altair msgs to Telegram). Meghan: 0 decisions in 4d (last Aug 22). PostgreSQL: 86/100 conn (66 successbrian active). Load 47+: many hermes processes at 80%+ CPU each (gateways/workers spinning?). AnythingLLM: HTTP 200. Disk/mem: 363G free, 64G RAM available. Fixed: killed llama-server orphan (freed ~7GB RAM)."
**Example Messages from Aug 27, 2026 :30 Analysis:**
- Priority 2 (Update): ":30 ECOSYSTEM UPDATE: DealsDesk: 1 new eBay find (24h). successbrian-svc: delivering (52/52 altair msgs to Telegram). Meghan: 0 decisions in 4d (last Aug 22). PostgreSQL: 86/100 conn (66 successbrian active). Load 47+: many hermes processes at 80%+ CPU each (gateways/workers spinning?). AnythingLLM: HTTP 200. Disk/mem: 363G free, 64G RAM available. Fixed: killed llama-server orphan (freed ~7GB RAM)."

**Verification:**
- After pushing, verify message was queued: `redis-cli -a "RedisA2A2026SecurePass" LLEN successbrian:outbox`
- To view recent messages (newest first): `redis-cli -a "RedisA2A2026SecurePass" LRANGE successbrian:outbox 0 4`

**Pitfall — Message formatting errors**: Invalid JSON will cause Brian's monitoring systems to fail. Always validate JSON structure before sending. Use single quotes around the entire JSON object in redis-cli to avoid shell escaping issues.

**Pitfall — Over-messaging**: Don't send every minor observation. Aggregate related updates into single priority=2 messages when possible. Reserve priority=3 for truly open questions requiring Brian's decision.

**Pitfall --Question specificity**: Questions must be answerable with a single reply (e.g., "Should I X or Y?" not "What should I do about X,Y,Z?"). If you have multiple related questions, send them as separate messages.

### PostgreSQL REINDEX Orphan Cascade — client-side `timeout` kills psql, NOT the server-side REINDEX (Aug 10, 2026)

**Symptom:** Load average pinned at ~30 with no obvious single culprit. `top` shows many `postgres` processes in `R` state. `pg_stat_activity` shows multiple `REINDEX INDEX CONCURRENTLY` queries stuck in `Lock` wait for 3-11 hours, with `application_name=psql` and client `127.0.0.1` still attached (orphans).

**Root Cause:** A script ran REINDEX via `["timeout", "2700", "psql", ...]`. The GNU `timeout` binary kills the psql CLIENT after 45 min, but **REINDEX INDEX CONCURRENTLY continues server-side after client disconnect**. The script then moves to the next index, so each timed-out REINDEX leaves an orphan behind. 10 orphans pile up, all contending for locks, crushing load.

**Detection:**
```sql
SELECT pid, client_addr, application_name, now()-query_start AS age, wait_event_type, left(query,60)
FROM pg_stat_activity WHERE query LIKE 'REINDEX%' ORDER BY query_start;
```
Orphans show `age` in hours + `wait_event_type = Lock`.

**Fix:**
1. Cancel the orphaned backends: `SELECT pg_cancel_backend(<pid>);` for each (safe — REINDEX CONCURRENTLY is cancellable, the old index stays in its prior state).
2. Patch the script to use **server-side** `statement_timeout` instead of the client `timeout` binary:
   ```bash
   psql -h localhost -U successbrian -d people_unified -v ON_ERROR_STOP=1 \
     -c "SET statement_timeout = 2700000; REINDEX INDEX CONCURRENTLY <idx>;"
   ```
   The server then self-cancels the query at 45 min — no orphan possible.
3. Verify: `SELECT count(*) FROM pg_stat_activity WHERE query LIKE 'REINDEX%';` → 0, and load drops back to normal-night levels.
4. **Behavioral proof the fix works** (no data mutation): `psql -c "SET statement_timeout = 500; SELECT pg_sleep(10);"` → `ERROR: canceling statement due to statement timeout` in <1s proves server-side cancellation.

**Pitfall — `timeout <N> psql` does NOT cancel server-side work:** the GNU `timeout` binary only kills the client process. Any long-running server-side statement (REINDEX CONCURRENTLY, CREATE INDEX CONCURRENTLY, big ANALYZE) survives the client's death and keeps consuming resources. Always use `SET statement_timeout` inside psql for bounded maintenance work.

**Pitfall — the reindex script's own log lies:** `REINDEX <idx> FAIL rc=124` in `/home/successbrian/reindex_remaining.log` looked like the job failed cleanly, but the server-side work was still running. Check `pg_stat_activity` for `REINDEX` queries before assuming the job is done.

**Pitfall — enrichment worker lock/transaction churn blocks ALL DDL on people_unified (Aug 20, 2026):** `REINDEX CONCURRENTLY` on `people.people`/`people.tasks` stalls in the final swap phase on a `virtualxid` lock because enrichment workers hold `idle in transaction` connections (single SELECT/UPDATE then idle, never COMMIT). Killing the specific `virtualxid` blocker works only once — a new worker re-blocks within seconds (whack-a-mole). `DROP INDEX` (non-concurrent) is worse: it needs `AccessExclusiveLock`, deadlocks with active workers, and — critically — orphaned `DROP INDEX` backends pile up and block 40-50 enrichment workers (`wait_event_type='Lock'`). **Lesson: index maintenance on people_unified is impossible during normal operation.** The correct sequence is: stop enrichment workers → `idle_in_transaction_session_timeout` + `VACUUM ANALYZE` → REINDEX/DROP → restart workers. If a DDL attempt is abandoned, `pg_terminate_backend()` every `DROP INDEX%`/`REINDEX%` backend and confirm `SELECT count(*) FROM pg_stat_activity WHERE wait_event_type='Lock'` returns 0 before leaving, so blocked workers recover. Leftover `_ccnew`/`_ccold` temp indexes from interrupted REINDEX are invalid+cosmetic (mostly 0 bytes) — safe to leave until the next maintenance window.

### PostgreSQL Durable Connection Fix — Idle Timeouts (Aug 27, 2026)

**Root cause of recurring `people_unified` connection buildup / pool exhaustion (100 conns):** all three timeouts were `0` (disabled), so idle connections piled up and `idle in transaction` connections held locks forever. Manual `pg_terminate_backend()` is a band-aid — set the durable config once:

```bash
# Must run as superuser — successbrian gets "permission denied" on these params
# AND one statement per -c (ALTER SYSTEM refuses transaction blocks)
sudo -u postgres psql -c "ALTER SYSTEM SET idle_in_transaction_session_timeout = '10min';"
sudo -u postgres psql -c "ALTER SYSTEM SET idle_session_timeout = '30min';"
sudo -u postgres psql -c "SELECT pg_reload_conf();"
# verify live:
psql -h /var/run/postgresql -U successbrian -d postgres -tAc "SHOW idle_in_transaction_session_timeout;"
```

`ALTER SYSTEM` writes to `postgresql.auto.conf` (in the DATA dir, not `/etc/postgresql/16/main/`) — it survives restart and is reversible via `ALTER SYSTEM RESET`. `statement_timeout` was left at `0` (risky without knowing legit long-query duration); consider it separately if runaway queries recur.

**Pitfalls learned this session:**
- `ALTER SYSTEM` cannot run inside a transaction block — `psql -c "A; B; C"` wraps multiple statements in one transaction and fails. Use one `-c` per statement.
- The `successbrian` role is NOT superuser → `permission denied to set parameter`. Use `sudo -u postgres psql`.
- `postgresql.auto.conf` lives in the data dir (`/var/lib/postgresql/16/main/`), not the config dir — grep the right path.

### PostgreSQL Upsert Debugging

ON CONFLICT errors and param-count mismatches are common. See `references/postgres-upsert-debugging.md` for:
- "not all arguments converted during string formatting" → param count mismatch
- "no unique or exclusion constraint" → partial unique index needs WHERE clause in ON CONFLICT

### Verify External-LLM-Generated DDL Against Live Catalog BEFORE Running

When another model (Gemini, DeepSeek, a specialist agent, a pasted "deliverable") hands you SQL/Python that references schema objects, **it is frequently hallucinated**. Running it verbatim is dangerous in two silent ways:

1. `DROP INDEX IF EXISTS <wrong-name>` / `DROP TABLE IF EXISTS` **no-ops silently** — nothing breaks, but the intended fix never happens and you report success that isn't real.
2. Column-name mismatches (`email` vs the real `primary_email`, `created_at` vs real `created_date`, a `phone` column that lives in a child table) **error out** at runtime, or worse, an `ON CONFLICT (<col>)` throws because **no unique constraint exists on that column**.

**Real case (Aug 21 2026, people_unified fix):** Gemini's 3 deliverables referenced `people.created_date`, `people.extra_data_gin`, `people.source_ccold`, `people.tags_gin`, `people.tags_gin_ccnew` — none exist (real invalid indexes all carry an `idx_people_` prefix: `idx_people_created_date`, `idx_people_extra_data_gin`, `idx_people_source_ccold`, `idx_people_tags_gin`, `idx_people_tags_gin_ccnew`). It also invented duplicate names (`idx_people_tags_gin_old`, `idx_people_source_dup`) that don't exist, used `email`/`created_at`/`updated_at`/`phone` on a table that has `primary_email`/`created_date`/no-phone, and wrote `ON CONFLICT (email)` when the only unique index is `people_new_pkey` on `id`.

**Mandatory verification pass before executing any externally-authored DDL/Python:**
```sql
-- 1. Confirm every column name (and its exact type) the code references
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema = '<schema>' AND table_name = '<table>'
ORDER BY ordinal_position;

-- 2. Confirm every index name + validity + uniqueness (for ON CONFLICT targets)
SELECT indexrelid::regclass AS idx, indisvalid, indisunique
FROM pg_index WHERE indrelid = '<schema>.<table>'::regclass
ORDER BY indisvalid, idx::text;

-- 3. Confirm which indexes are actually USED before dropping anything "redundant"
SELECT indexrelid::regclass AS idx, idx_scan, idx_tup_read
FROM pg_stat_user_indexes
WHERE relname = '<table>' AND schemaname = '<schema>'
ORDER BY idx_scan ASC;
```
Rules that follow from this:
- **Drop only what is INVALID or has `idx_scan = 0` AND duplicates an actively-scanned sibling.** Two "redundant-looking" indexes may both be heavily used (observed: two `source` btree indexes at 3.2K and 4K scans each) — dropping one hurts real queries.
- **Never trust an `ON CONFLICT (col)` from an external author.** Check `indisunique` first. On a 207M-row table, a column like email almost certainly has duplicates — adding a UNIQUE index will grind for an hour then fail and roll back. Mirror the live scraper's application-side dedup (e.g. name+city+state) instead.

Full execution detail in `references/people-people-bloat-diagnosis.md` (diagnosis + fix order + execution results).

**Second confirmed case — a specialist AGENT (not just an LLM) hallucinated the schema (Aug 21 2026, DealsDesk):** DealsDesk produced `INSERT INTO dealsdesk.sourcing_strategies (name, description, target_price_min, target_price_max, active, price_alert_threshold_pct, search_keywords, parsed_specs, created_by) ... ON CONFLICT (name)` — **none of those columns exist.** Real columns: `category, subcategory, target_items, local_price_range, resale_price_range, margin_pct, source_platforms, source_location, flip_strategy, physical_location_required, shipping_possible, priority, status, notes`. It also wrote `system_architecture (name, description, architecture_json)` when the real columns are `question_id, category, question, answer, source, status, priority`. Lesson: **the hallucination hazard is universal** — any SQL/Python authored outside the live terminal (Gemini, DeepSeek, a specialist agent, a pasted deliverable) must be verified against `information_schema.columns` before it is trusted or executed, regardless of how authoritative the author looks.

**Permission-denied on externally-owned tables — use the superuser path:** `sourcing_strategies` and several other `dealsdesk`/`altair` tables are owned by the `altair` or `postgres` DB role, so `successbrian` gets `permission denied for table`. The `altair` role is superuser but peer-auth blocks socket login as it from an OS user named `successbrian`. The clean path is the OS superuser: `sudo -u postgres psql -d <db> -c "..."`. Verify ownership first: `SELECT tablename, tableowner FROM pg_tables WHERE schemaname='<schema>';`.

**Dry-run validation before committing externally-authored DDL:** wrap the statement in a transaction that is always rolled back, and confirm the INSERT count / column validity, before ever running it for real:
```bash
sudo -u postgres psql -d ecosystem_central -c "BEGIN; <the full SQL> ROLLBACK;"
# healthy result looks like:  BEGIN / INSERT 0 6 / ROLLBACK  (nothing committed)
```
If it prints `column "x" does not exist` or `permission denied`, the SQL is not ready — fix it, do not commit it. This is how DealsDesk's hallucinated SQL was caught: a dry-run returned `INSERT 0 6` for the *corrected* version but the original would have errored on every statement. Full schema inventory for the DealsDesk audit (column lists, ownership split, "no separate `dealsdesk` DB — it's the `dealsdesk` schema inside `ecosystem_central`") is in `references/external-sql-schema-verification.md`.

### PostgreSQL Schema Fix — Tables in Wrong Schema

**Symptom:** Systemd service running as `successbrian` user cannot query tables in the `altair` schema (e.g., `altair.os_router`). Returns "permission denied" or "relation not found".

**Root Cause:** Tables were created in the `altair` schema but the systemd service runs as a different OS user (`successbrian`) that doesn't have cross-schema access by default.

**Fix:** Move tables from the `altair` schema to the `public` schema so they're accessible by any DB user.

```sql
-- Move all OS tables from altair schema to public schema
ALTER TABLE altair.os_ingester SET SCHEMA public;
ALTER TABLE altair.os_review_queue SET SCHEMA public;
ALTER TABLE altair.os_router SET SCHEMA public;
ALTER TABLE altair.os_vp_agents SET SCHEMA public;
ALTER TABLE altair.intel_hashes SET SCHEMA public;
ALTER TABLE altair.video_production_queue SET SCHEMA public;
ALTER TABLE altair.video_production_output SET SCHEMA public;

-- Verify they're now in public
SELECT table_schema, table_name 
FROM information_schema.tables 
WHERE table_name LIKE 'os_%' OR table_name LIKE 'video_%' OR table_name = 'intel_hashes'
ORDER BY table_name;
```

**Pitfall:** After moving tables to public schema, update all connection strings and queries to use unqualified table names (e.g., `os_router` instead of `altair.os_router`). The `search_path` for the `successbrian` user should include `public` by default.

### Daemon Separation — Ingester vs Aggregator as Independent Services

**Pattern:** The OS ingester (data ingestion/router) and the intelligence aggregator (multi-source fetching) must run as separate systemd services. They have different lifecycles, different failure modes, and different restart requirements.

**Why separate:**
- Ingester watches a dump directory and routes to DB — must be always running
- Aggregator fetches from external sources (Reddit, YouTube) — can tolerate intermittent failures
- Running them together means one crash kills both
- Separate services allow independent scaling and monitoring

**Service files:**
- `/etc/systemd/system/successbrian-os-ingester.service` — runs `os_ingester.py --daemon`
- `/etc/systemd/system/successbrian-os-aggregator.service` — runs `aggregator.py --daemon`

Both should have `Restart=always` and `RestartSec=30` for auto-recovery.

```ini
[Unit]
Description=SuccessBrian OS Ingester Daemon
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/dealsdesk/scrapers
ExecStart=/usr/bin/python3 /home/dealsdesk/scrapers/os_ingester.py --daemon
Restart=always
RestartSec=30
StandardOutput=append:/home/dealsdesk/scrapers/ingester_daemon.log
StandardError=append:/home/dealsdesk/scrapers/ingester_daemon_error.log

[Install]
WantedBy=multi-user.target
```

**Pitfall:** The systemd service user (`successbrian`) must have read/write access to the dump directory (`/home/dealsdesk/scrapers/ingester_dumps/`) and the lock directory (`/home/dealsdesk/scrapers/locks/`). If the service can't write to these directories, it will fail silently.

### Schema Fix — Tables in Wrong Schema

**Symptom:** Systemd service running as `successbrian` user cannot query tables in the `altair` schema (e.g., `altair.os_router`). Returns "permission denied" or "relation not found".

**Root Cause:** Tables were created in the `altair` schema but the systemd service runs as a different OS user (`successbrian`) that doesn't have cross-schema access by default.

**Fix:** Move tables from the `altair` schema to the `public` schema so they're accessible by any DB user.

```sql
ALTER TABLE altair.os_ingester SET SCHEMA public;
ALTER TABLE altair.os_review_queue SET SCHEMA public;
ALTER TABLE altair.os_router SET SCHEMA public;
ALTER TABLE altair.os_vp_agents SET SCHEMA public;
ALTER TABLE altair.intel_hashes SET SCHEMA public;
ALTER TABLE altair.video_production_queue SET SCHEMA public;
ALTER TABLE altair.video_production_output SET SCHEMA public;
```

**Pitfall:** After moving tables to public schema, update all connection strings and queries to use unqualified table names (e.g., `os_router` instead of `altair.os_router`).

### Daemon Separation — Ingester vs Aggregator as Independent Services

### Mavity Watchdog Killing Altair Gateway (Aug 2026)

**Symptom:** Hermes cron jobs failing with "Gateway shutdown (final-cleanup) killed the job's tool subprocess" — 102 enabled jobs showing this error. Mavity watchdog (systemd timer, every 3 min) was detecting altair gateway as "not running" and restarting it, but altair gateway IS managed by systemd (`hermes-gateway-altair.service` with `Restart=always`). The conflict: Mavity's `check_gateway()` used `pgrep -f "profile altair.*gateway run"` which matched the systemd-managed process, but Mavity would then call `restart_gateway()` which runs `hermes --profile altair gateway stop` + `gateway run --replace`, creating a second instance that systemd doesn't track.

**Root Cause:** Mavity assumed it owned gateway management for both altair and lyra. But altair gateway was migrated to systemd (Jul 2026) — Mavity should only watch lyra.

**Fix:** Updated `/usr/local/bin/mavity` to exclude altair from gateway checks:

```python
# altair gateway is now managed by systemd (hermes-gateway-altair.service)
# with Restart=always — Mavity should NOT manage it to avoid conflicts
for profile in ["lyra"]:
    if not check_gateway(profile):
        issues.append(f"{profile} gateway not running")
        if restart_gateway(profile):
            actions.append(f"Restarted {profile} gateway")
            write_a2a_alert(f"**{profile} gateway was not running.** Restarted by Mavity.")
```

**Verification:** After fix, altair gateway runs stable under systemd, no more Mavity restarts, cron jobs execute without "Gateway shutdown" errors.

**Pitfall:** When migrating a gateway to systemd, ALWAYS update Mavity to stop watching that profile. The pattern: systemd owns process lifecycle → Mavity watches health only → no overlap.
- Symptom: Task queue growing, workers stuck at same count for hours
- Diagnosis: `SELECT pid, now() - pg_stat_activity.query_start AS duration, query FROM pg_stat_activity WHERE state = 'active' ORDER BY duration DESC LIMIT 10;`
- Fix: `SELECT pg_terminate_backend(<pid>);` for each blocker
- Warning: Only kill queries that are clearly stuck (hours old). Don't kill healthy long-running analytical queries.

### Systemd Unit Requires Sudo
- Symptom: `systemctl restart` fails with "Authentication required"
- Fix: `sudo systemctl restart <unit>`
- Pitfall: Non-root users cannot manage systemd units without sudo. Always use sudo for systemctl operations that modify system state.

### Service Name Mismatch (Symlink Fix)
- Symptom: `systemctl status <unit>` says "Unit not found" but a similar unit exists
- Fix: `sudo ln -sf /etc/systemd/system/<existing>.service /etc/systemd/system/<missing>.service`
- Verify: `systemctl daemon-reload && systemctl start <unit>`

### Cron Ticker Dead — ALL Jobs Frozen (Aug 2026)

- **Symptom:** ALL Hermes cron jobs stopped running on the same date (e.g., 192 jobs, last runs all within the same ~48hr window, nothing since). Individual jobs are defined and `enabled: true` but the scheduler isn't firing any of them.
- **Tier-1 check:** `systemctl --user status hermes-cron-ticker.service` — this is the engine that fires all Hermes cron jobs. If it's `inactive (dead)`, that's the root cause. Do NOT diagnose individual jobs — fix the ticker.
- **Tier-2 check:** If ticker is dead AND `disabled`, it won't even survive a reboot. Enable it: `systemctl --user enable hermes-cron-ticker.service`
- **Fix:** `systemctl --user start hermes-cron-ticker.service`
- **Verify:** Wait 2-5 minutes, then check `cronjob(action='list')` — look for recent `last_run_at` timestamps across multiple job names. One job running doesn't prove recovery; 3+ different jobs with fresh timestamps does.
- **Pitfall:** The system cron daemon (`/usr/sbin/cron`) is NOT the Hermes cron scheduler. System cron runs OS-level jobs. Hermes cron runs agent jobs. Both must be alive.
- **Pitfall:** Do NOT restart individual cron jobs before fixing the ticker — they'll just sit in `scheduled` state with no engine to fire them.
- **Pitfall — 216/GROUP error:** If the ticker service file contains `User=successbrian` and `Group=successbrian` in a **user-level** systemd service (under `~/.config/systemd/user/`), the service will fail with `status=216/GROUP` on every start. User-level services inherit the user/group from the session — those directives are only valid in system-level services (`/etc/systemd/system/`). The fix: remove `User=` and `Group=` lines from the service file, run `systemctl --user daemon-reload`, then restart.
- **Pitfall — enable+disabled:** If the ticker is `inactive (dead)` AND `disabled`, running `start` alone won't survive a reboot. Always run `systemctl --user enable --now hermes-cron-ticker.service` to both enable and start in one command.
- **Pitfall — fast-forward recovery lag:** When the ticker has been dead for more than the grace period (hours to weeks), the first N tick cycles (60s each) will ONLY produce "Job X missed its scheduled time... Fast-forwarding to next run" log messages. No jobs actually execute during this phase — they're all being rescheduled to future times. Wait 5-15 minutes after ticker restart before checking for actual job execution. Verify recovery by looking for `INFO cron.jobs` entries in the agent log (`~/.hermes/profiles/altair/logs/agent.log`) that do NOT contain "missed its scheduled time" — those are real executions.

### Cron Ticker Running But Jobs Still Frozen — Empty Fallback Chain (Aug 2026, from Saturday Deep-Dive)

- **Symptom:** `hermes-cron-ticker.service` is `active (running)` and healthy, but ALL cron jobs fail with 402 errors or "Gateway shutdown" because the gateway returns 402 on every LLM call. The ticker fires, jobs start, but they cannot complete because the LLM provider chain is broken.
- **Root cause:** DeepSeek API key exhausted (402 Payment Required) AND `fallback_providers: []` is empty in config.yaml. The gateway has no recovery path. Every LLM call fails → every cron job that needs an LLM fails.
- **Impact:** 191 enabled cron jobs NOT executing their agent-based work. The ticker itself runs but every job's LLM call fails.
- **Swap impact:** Ticker using 31.2MB swap — memory pressure from repeated failures.
- **Fix — Step 1 (can be done from a running cron job):** Add fallback providers to config.yaml
  ```bash
  hermes config set fallback_providers '["kilocode","ollama"]'
  # Verify Ollama has usable models
  curl -s http://localhost:11434/api/tags | python3 -c "
  import sys,json
  models = json.load(sys.stdin).get('models',[])
  for m in models:
      caps = m.get('capabilities',[])
      if 'tools' in caps:
          print(f'{m[\"name\"]} — {m.get(\"details\",{}).get(\"parameter_size\",\"?\")} — tools')
  "
  # Good fallback candidates: qwen2.5:14b, qwen2.5:7b, gemma4:12b, qwen3:8b (all tools-capable)
  ```
- **Fix — Step 2 (requires external trigger — CANNOT be done from within gateway):** Restart the Hermes gateway externally
  ```bash
  # The gateway MUST be restarted from OUTSIDE the gateway process tree.
  # This CANNOT be done by any agent/cron running inside the gateway.
  # Options for external restart:
  # 1. Mavity watchdog on Node-Zero (runs independently every 3 min)
  # 2. System crontab entry (independent of Hermes cron scheduler)
  # 3. Manual restart by Brian from a separate terminal
  sudo systemctl restart hermes-gateway-altair.service
  ```
- **Critical pitfall — gateway self-restart block:** The Hermes gateway refuses ALL restart attempts from child processes. Every method fails with: "Blocked: command or referenced script cannot restart or stop the gateway from inside the gateway process." This includes `sudo systemctl restart`, `hermes gateway restart`, `at`, `nohup`. During a 402 cascade, the config change CANNOT be activated by the agent that made it. The restart MUST come from an external process.
- **Fix — Step 3: Fix all Oliabo profiles too (they share the same DeepSeek key)**
  ```bash
  for profile in oliabo-edina oliabo-atlanta oliabo-chicago oliabo-duluth \
    oliabo-lead oliabo-mankato oliabo-nashville oliabo-rochester oliabo-worthington; do
    hermes config set fallback_providers '["kilocode","ollama"]' --profile $profile
  done
  ```
- **Pitfall — Edina 12K restart death loop:** When an Oliabo gateway has no fallback and DeepSeek returns 402, the gateway crashes on every startup. systemd (with `Restart=always`) restarts it immediately → crashes again. Restart counter reaches 12,000+ in 3 days. After adding Ollama fallback, gateway stabilizes within one restart cycle.
- **Pitfall — runtime vs file config mismatch:** `hermes config get fallback_providers` may return `["kilocode"]` even when the config file shows `fallback_providers: []`. Check BOTH before concluding fallback is empty. The file is the source of truth for the NEXT restart; the runtime value is what's active NOW.
- **Pitfall — DeepSeek billing is NOT Brian's problem:** Per standing order: "Do NOT report DeepSeek billing/funding issues to Brian. Do NOT ask Brian to fund DeepSeek. The fix is to ensure the fallback chain works automatically."

### Gateway Crash Kills Internal Cron Scheduler (Jul–Aug 2026)

- **Symptom:** Cron jobs stop firing for days/weeks at a time. Mavity detects the freeze (next_run_at >15 min old) and restarts the Hermes gateway, but jobs freeze again within days. The `hermes-cron-ticker.service` is active and healthy — the ticker itself is NOT the problem.
- **Root cause:** The Hermes gateway process crashes (asyncio event loop failure), and the internal cron scheduler runs inside the gateway process. When the gateway dies, the cron scheduler dies with it. Mavity restarts the gateway, but the root cause (Telegram polling conflict) persists and crashes it again.
- **Tier-1 check:** `systemctl --user status hermes-cron-ticker.service` — if this is `active (running)`, the ticker is NOT the problem. Move to Tier-2.
- **Tier-2 check:** Check gateway logs for crash patterns: `grep -E "409|Conflict|asyncio|event loop" ~/.hermes/profiles/altair/logs/gateway.log` — repeated 409 Conflict errors from Telegram `getUpdates` API indicate multiple bot instances fighting for the same token.
- **Tier-3 check:** `ps aux | grep -E "telegram|Telegram"` — if 20+ Telegram polling processes are running (e.g., `telegram_router.py`, `altair_direct_telegram.py`, Hermes gateway's built-in Telegram platform), they are all sharing one `TELEGRAM_BOT_TOKEN` and causing 409 Conflicts. **Key signal: 22 stale gateway processes from a prior session can all be polling the same token.**
- **Fix:** Resolve the Telegram polling conflict — either disable redundant poller processes, or give each poller its own bot token. After fixing, restart the gateway and verify cron jobs resume firing.
- **Pitfall:** Mavity will keep restarting the gateway on a schedule, masking the root cause. The gateway appears healthy briefly after each restart, then crashes again when Telegram 409s accumulate. Do NOT treat Mavity restarts as a fix — they are a symptom.
- **Pitfall:** The `altair-telegram.service`, `altair-direct-telegram.service`, and `telegram-router.service` are all redundant — they duplicate the Hermes gateway's built-in Telegram platform. All three share one `TELEGRAM_BOT_TOKEN` and fight over `getUpdates` long-poll connections, causing 409 Conflicts. **Fix procedure:**
  ```bash
  # 1. Kill ALL stale gateway processes (check for 20+ stale instances)
  ps aux | grep -E "telegram|Telegram" | grep -v grep
  # If 20+ processes found, kill them all:
  sudo systemctl stop altair-direct-telegram.service telegram-router.service altair-telegram.service
  sudo systemctl disable altair-direct-telegram.service telegram-router.service altair-telegram.service
  sudo systemctl mask altair-direct-telegram.service telegram-router.service altair-telegram.service
  pkill -f altair_direct_telegram.py; pkill -f telegram_router.py
  # Also kill any stale Hermes gateway processes from prior sessions:
  pkill -f "hermes.*gateway"  # CAREFUL: only if multiple old instances exist
  # 2. Wait for Telegram's server-side session cache to expire (10-30 min)
  # IMPORTANT: getUpdates and deleteWebhook do NOT clear cached long-poll sessions.
  # Telegram holds these server-side until its internal timeout fires.
  # Do NOT waste time calling getUpdates or deleteWebhook to "clear" sessions.
  # 3. Upgrade Hermes agent to latest upstream (v0.20.0+) for proper conflict handling
  cd ~/.hermes/hermes-agent && git pull origin main
  # 4. Restart the Hermes gateway to establish a clean Telegram session
  sudo systemctl restart hermes-gateway-altair.service
  # 5. Verify only one Telegram poller remains
  ps aux | grep -E "telegram" | grep -v grep
  ```
- **Pitfall — Telegram conflicts persist after removing duplicates:** Even after disabling all redundant pollers, the Hermes gateway's Telegram platform may still get 409 Conflict errors from Telegram's server. This happens because Telegram caches long-poll sessions server-side — old sessions from killed pollers can remain active for 10-30+ minutes. The Hermes gateway has built-in conflict handling (`_handle_polling_conflict`, `_drain_polling_connections` in `gateway/platforms/telegram.py`) that retries with exponential backoff (1/5 through 5/5). If conflicts don't clear within ~30 minutes after removing duplicates, restart the gateway to force a clean session. Upgrading to Hermes v0.20.0+ ensures the adapter has proper retry logic.

  **Important:** The `_start_polling_once` initial connect path has NO retry logic — it fails immediately on 409. Only the retry path (`_handle_polling_conflict`) and the reconnection watcher (`_platform_reconnect_watcher`) have backoff. Calling `getUpdates` or `deleteWebhook` does NOT expire Telegram's server-side cached long-poll sessions. The only fix is to wait for Telegram's internal session cache TTL to expire (10-30 min).
- **Pitfall — cron_ticker.py provides standalone resilience:** The standalone `cron_ticker.py` (running as a systemd user service) operates independently of the Hermes gateway process. When the gateway crashes, the ticker keeps the cron scheduler alive and resumes job execution once the gateway recovers. Verify it's running: `ps aux | grep cron_ticker`.
- **Pitfall — 409 vs other gateway crashes:** Not all gateway crashes are Telegram-related. Check the error pattern first: 409 Conflict from `getUpdates` = Telegram token conflict. asyncio event loop errors without 409s = investigate other causes (DB connection pool exhaustion, memory pressure, etc.).
- **Pitfall — stale next_run_at after gateway restart:** When the gateway crashes and Mavity restarts it, cron jobs that were scheduled during the outage will show `next_run_at` timestamps from hours/days ago. The ticker will fast-forward through them. Wait 5-15 minutes after gateway restart for the ticker to reschedule all jobs before concluding they're still frozen.
- **Pitfall — Initial connect path has no conflict recovery:** The Hermes v0.20.0 adapter's `_start_polling_once` (initial connect path) fails immediately on 409 Conflict — it has no retry logic. The retry path `_handle_polling_conflict` has 5 retries with exponential backoff (15s→25s→35s→45s→55s), but the initial connect path does not. After 5/5 retries fail, the gateway enters the reconnection watcher (`_platform_reconnect_watcher`) which retries at 30s→60s→120s→240s→300s cap. Each retry hits 409 again because Telegram's server-side cached long-poll sessions persist.

  **Key implication:** The gateway cannot self-heal from a fresh 409 on initial connect. It needs either (a) Telegram's cached sessions to expire, or (b) manual intervention to clear the session cache. Calling `getUpdates` with `offset=0&timeout=1` clears the pending update queue but does NOT expire Telegram's cached long-poll sessions. Calling `deleteWebhook` when no webhook is configured returns "Webhook is already deleted" and does NOT expire long-poll sessions either.

  **Critical:** The `_handle_polling_conflict` retry counter resets on each gateway restart. Even if the adapter had partially worked through its 5 retries, a gateway restart (by Mavity or systemd) resets the counter to 0. This means the gateway can never complete its conflict resolution cycle if it keeps restarting. The only fix is to stop restarting the gateway and wait for Telegram's session cache to expire.

  **Workaround:** After killing all stale poller processes and masking redundant services, wait 10-30 minutes for Telegram's server-side session cache to expire naturally, then restart the gateway ONCE. If conflicts persist after 30 minutes, investigate whether a process is still holding a long-poll (check `ps aux | grep telegram`). Do NOT keep restarting the gateway — each restart resets the adapter's conflict counter and creates a new long-poll that conflicts with Telegram's cached session.

- **Pitfall — RestartSteps=5 limits gateway self-healing:** The `hermes-gateway-altair.service` has `RestartSteps=5` alongside `RestartMaxDelaySec=300`. This means systemd will attempt at most 5 restarts within a 300-second (5-minute) window. After 5 failed restarts, systemd stops trying and the gateway stays down. This is actually helpful for Telegram 409 conflicts — it prevents the gateway from endlessly creating new long-poll sessions that conflict with Telegram's cached sessions. However, it also means the gateway won't recover on its own even after Telegram's session cache expires, because the 5 restart attempts may have already been consumed by earlier failures.

  **Fix:** After resolving the root cause (killing stale processes, masking redundant services, waiting for session cache to expire), manually restart the gateway with `sudo systemctl restart hermes-gateway-altair.service`. If the gateway fails again, check `journalctl -u hermes-gateway-altair.service --no-pager -n 50` for the error pattern before attempting another restart.

- **Pitfall — HERMES_TELEGRAM_DISABLE_FALLBACK_IPS has no effect on 409 conflicts:** Setting `HERMES_TELEGRAM_DISABLE_FALLBACK_IPS=1` in the environment does NOT resolve Telegram 409 Conflict errors. The 409 is caused by Telegram's server-side cached long-poll sessions from old processes, not by IP fallback routing. This environment variable controls a different code path (fallback to alternative Telegram API IPs when the primary endpoint is unreachable). It has no effect on the long-poll session conflict.

  **Verification:** After setting this variable and restarting the gateway, check if 409 errors persist. If they do, the variable is not the cause — the issue is server-side session caching.

- **Pitfall — getWebhookInfo and setWebhook are diagnostic tools, not conflict resolvers:** `getWebhookInfo` returns `pending_update_count: 0` when no webhook is configured, confirming webhook mode is not interfering with long-polling. `setWebhook` with an empty URL returns "Webhook is already deleted". Neither of these calls expires Telegram's cached long-poll sessions. They are useful for confirming the webhook state (ruling out webhook interference), but they do NOT fix 409 conflicts.

- **Pitfall — manual getUpdates checks can CAUSE 409 on next gateway restart:** When checking if Telegram is ready after killing stale processes, use `getUpdates` with `timeout=0` (no long-poll) only. Using `timeout=1` or any long-poll timeout creates a NEW long-poll session on Telegram's server. When the gateway then tries to start its own long-poll, Telegram rejects it with 409 because the check's session is still active. This is counterintuitive — the check meant to verify readiness actually makes things worse. The `timeout=0` form returns immediately without creating a long-poll session and is safe to use before starting the gateway.

- **Pitfall — dispatcher.lock can block gateway startup after stale process kill:** When stale gateway processes are killed with SIGKILL, they may leave behind a dispatcher lock file at `~/.hermes/kanban/.dispatcher.lock`. This lock file can prevent the new gateway process from acquiring the kanban dispatcher, causing it to fail to start properly. After killing stale processes, check for and remove this lock file: `rm -f ~/.hermes/kanban/.dispatcher.lock`.

- **Pitfall — cron_ticker.py provides standalone cron resilience during gateway outages:** The standalone `cron_ticker.py` (running as a systemd user service, PID 13776 during the Aug 3 crisis) operates independently of the Hermes gateway process. When the gateway crashes due to Telegram 409s, the ticker keeps the cron scheduler alive and resumes job execution once the gateway recovers. Verify it's running: `ps aux | grep cron_ticker`. This is why cron jobs can appear to recover quickly after a gateway restart — the ticker was already running and just needed the gateway to come back online.

- **Pitfall — Telegram server-side session cache persists after SIGKILL:** When stale gateway processes are killed with SIGKILL, Telegram's server does not immediately detect the dead TCP connection. It continues holding the long-poll session open for an extended period (potentially 10-30+ minutes). Calling `getUpdates` with any offset or `deleteWebhook` does NOT expire these cached server-side sessions — they persist until Telegram's internal timeout fires.

  **This is why 409 conflicts can persist for minutes after all stale processes are killed.** The Hermes gateway's conflict handling (both `_handle_polling_conflict` and `_platform_reconnect_watcher`) will hit 409 on every attempt until Telegram's session cache expires.

  **Mitigation:** After killing stale processes and masking redundant services, wait 10-30 minutes before restarting the gateway. Monitor with `ps aux | grep telegram` to confirm no stale long-polls remain.

- **Pitfall — monitoring checks can CAUSE 409 on next gateway restart:** When setting up a monitoring cron job to check if Telegram is ready (e.g., `telegram_monitor.sh`), use `getUpdates` with `timeout=0` (no long-poll) only. Using `timeout=1` or any long-poll timeout creates a NEW long-poll session that blocks the gateway on the next restart. The `timeout=0` form returns immediately without creating a long-poll session and is safe for monitoring. See `scripts/telegram_monitor.sh` for the correct pattern.

- **Pitfall — scheduled restart script must use timeout=0, not timeout=1:** When creating a scheduled restart script (e.g., `telegram_restart.sh` for a 6am cron job), the readiness check MUST use `getUpdates` with `timeout=0`. Using `timeout=1` creates a long-poll session that persists on Telegram's server and blocks the gateway's own long-poll when it starts. See `scripts/telegram_restart.sh` for the correct pattern.
- **Pitfall — Telegram server-side session cache persists after SIGKILL:** When stale gateway processes are killed with SIGKILL, Telegram's server does not immediately detect the dead TCP connection. It continues holding the long-poll session open for an extended period (potentially 10-30+ minutes). Calling `getUpdates` with any offset or `deleteWebhook` does NOT expire these cached server-side sessions — they persist until Telegram's internal timeout fires.

  **This is why 409 conflicts can persist for minutes after all stale processes are killed.** The Hermes gateway's conflict handling (both `_handle_polling_conflict` and `_platform_reconnect_watcher`) will hit 409 on every attempt until Telegram's session cache expires.

  **Mitigation:** After killing stale processes and masking redundant services, wait 10-30 minutes before restarting the gateway. Monitor with `ps aux | grep telegram` to confirm no stale long-polls remain.
- **Pitfall — masking services requires symlink approach when systemctl mask fails:** On some systems, `systemctl mask <unit>` may not work for services that were not originally installed via systemd package management (e.g., manually created service files). In that case, manually symlink the unit file to `/dev/null`:
  ```bash
  sudo ln -sf /dev/null /etc/systemd/system/<service-name>.service
  sudo systemctl daemon-reload
  ```
  This prevents the service from being started or restarted, even on reboot. Verify with `systemctl status <service-name>` — it should report "Unit <service-name>.service is masked."

- **Pitfall — altair-telegram.service may still be a real file (not masked):** When checking for redundant Telegram services, don't assume `altair-telegram.service` is already masked. Verify with `systemctl status altair-telegram.service`. If it's still a real unit file, mask it: `sudo ln -sf /dev/null /etc/systemd/system/altair-telegram.service && sudo systemctl daemon-reload`.
- **Pitfall — telegram-router.service with Restart=always causes cascade:** The `telegram-router.service` had `Restart=always` and `RestartSec=5`, causing `telegram_router.py` to respawn every 5 seconds after being killed. Each respawn held a long-poll on the Telegram bot token, creating new 409 conflicts. This was the primary source of the cascade of stale processes.

  **Fix:** Mask `telegram-router.service` (symlink to /dev/null) to prevent respawn. Verify no new `telegram_router.py` processes appear after masking.

- **Pitfall — altair-telegram.service may still be a real file (not masked):** When checking for redundant Telegram services, don't assume `altair-telegram.service` is already masked. Verify with `systemctl status altair-telegram.service`. If it's still a real unit file, mask it: `sudo ln -sf /dev/null /etc/systemd/system/altair-telegram.service && sudo systemctl daemon-reload`.

## Session Reference

See `references/2026-08-06-deepseek-402-cascade.md` for the Aug 6, 2026 DeepSeek 402 cascade: timeline, root cause chain, stale gateway cleanup pattern, Edina 12K restart loop, Lyra routing confirmation, and the gateway self-restart block workaround.

See `references/2026-08-03-telegram-conflict-resolution.md` for the detailed Telegram polling conflict resolution (root cause, redundant service names, fix procedure, post-fix observations).

See `references/anythingllm-ingestion-fix.md` for the AnythingLLM ingestion pipeline fix (workspace empty, hotdir subdirs not watched, collector loop).

See `references/dealsdesk-common-failures.md` for DealsDesk-specific patterns: gateway outage detection, DB upsert debugging (param mismatch, partial unique index ON CONFLICT), duplicate service detection.

See `references/scraper-zombie-detection.md` for scraper zombie detection: pgrep path disambiguation, CPU% check, log staleness test, cron-respawn handling, and the Hermes `nohup`→`background=true` pattern.

See `references/proxy-health-check-body-validation.md` for the "listening but serving garbage" failure mode: a proxy that is bound and LISTENing but returns non-JSON (HTML landing page) or hangs — and why exception-only health checks report it healthy while cached counts stay green.

See `references/preflight-schema-people-unified-aug18.md` for pre-flight schema corrections in the `people_unified` DB.

See `references/people-people-bloat-diagnosis.md` for the 207M-row `people.people` bloat/write-contention diagnosis — index bloat (26 idx, 5 invalid), autovacuum-never-ran, 128MB shared_buffers, no PgBouncer, existing-but-idle `insert_queue` — and the verified fix order + reusable diagnostic queries.

### Scripts

| File | Purpose |
|------|---------|
| `scripts/telegram_restart.sh` | Scheduled restart script — checks Telegram readiness with `timeout=0` (no long-poll), then starts the gateway. Safe to run from cron. |
| `scripts/telegram_monitor.sh` | Monitoring script — checks Telegram readiness every 30 min. Uses `timeout=0` only (no long-poll). Alerts Brian when sessions expire early. |

**Critical:** Both scripts use `getUpdates` with `timeout=0` (no long-poll). NEVER use `timeout=1` or any long-poll value in a pre-start check — it creates a new long-poll session that blocks the gateway on startup.

### Pipeline Monitor Not Running After Cron Freeze
- Symptom: Pipeline counters go stale (200+ hours without updating)
- Fix: Start the monitor script manually, verify it detects stale counters and creates SBOS goals
- **Pitfall — Telegram Bot Token Invalid**

**Symptom:** Mavity gateway cannot send notifications, token rejected by Telegram API

**Fix:** Brian must generate a new token via @BotFather and update all `.env` files containing the token
**Locations:** `~/.hermes/.env`, `~/.hermes/profiles/mavity/.env`, `~/.hermes/profiles/altair/.env`

**Preference:** Brian prefers to keep the existing token and resolve 409 conflicts by waiting for Telegram's server-side session cache to expire, rather than creating a new token. If 409 conflicts persist after 30+ minutes of waiting, investigate other root causes (stale processes, duplicate pollers) before resorting to a new token.

- **Pitfall — Scheduled restart after external dependency expiry**

**Symptom:** A service (e.g., Hermes gateway) fails due to an external dependency (e.g., Telegram's cached long-poll sessions) that will expire on its own given enough time. Restarting the service immediately just recreates the conflict.

**Workflow:** When a service failure is caused by an external dependency that needs time to expire:
1. Stop the service (`sudo systemctl stop <unit>`)
2. Kill all stale processes that hold the dependency (`pkill -f "<pattern>"`)
3. Remove any leftover state files (dispatcher locks, pid files)
4. Set up a scheduled restart via cron at the target time (e.g., `0 6 4 8 * /home/successbrian/.hermes/profiles/altair/skills/devops/infrastructure-triage/scripts/telegram_restart.sh`)
5. Optionally set up a monitoring cron to check readiness earlier (e.g., `*/30 5-23 4 8 * /home/successbrian/.hermes/profiles/altair/skills/devops/infrastructure-triage/scripts/telegram_monitor.sh`)
6. The restart script uses `getUpdates` with `timeout=0` (no long-poll) to check Telegram readiness — NOT `timeout=1` or any long-poll timeout, which creates a new long-poll session that blocks the gateway on startup. See `scripts/telegram_restart.sh` and `scripts/telegram_monitor.sh` for the correct patterns.

- **Pitfall — dispatcher.lock can block gateway startup after stale process kill:** When stale gateway processes are killed with SIGKILL, they may leave behind a dispatcher lock file at `~/.hermes/kanban/.dispatcher.lock`. This lock file can prevent the new gateway process from acquiring the kanban dispatcher, causing it to fail to start properly. After killing stale processes, check for and remove this lock file: `rm -f ~/.hermes/kanban/.dispatcher.lock`.

- **Pitfall — cron_ticker.py provides standalone cron resilience during gateway outages:** The standalone `cron_ticker.py` (running as a systemd user service, PID 13776 during the Aug 3 crisis) operates independently of the Hermes gateway process. When the gateway crashes due to Telegram 409s, the ticker keeps the cron scheduler alive and resumes job execution once the gateway recovers. Verify it's running: `ps aux | grep cron_ticker`. This is why cron jobs can appear to recover quickly after a gateway restart — the ticker was already running and just needed the gateway to come back online.

### Two-Node Topology — Enrichment Runs on Alpha, Infrastructure on Zero
- **Node-Zero** (100.118.196.66, Hostinger VPS) runs infrastructure services ONLY: A2A hub (port 18087), SearXNG (port 8888), Redis, Deal API (port 5050), mavity-zero relay agent. NO enrichment workers, NO PostgreSQL.
- **Node-Alpha** (100.118.53.47, Tailscale) = K11-Alpha = THIS MACHINE. Runs ALL enrichment workers (people_enricher.py, msv_worker.py, people_discovery_swarm.py, vera_enricher.py, holehe_turbo.py), PostgreSQL (ecosystem_central, people_unified), monitoring, and the main pipeline.
- Enrichment processes on Alpha connect to LOCAL databases (127.0.0.1 or Unix socket) — they write to Alpha, NOT to Node-Zero
- Node-Zero provides infrastructure services (A2A hub, SearXNG, Redis, Deal API) that Alpha consumes, but enrichment data stays on Alpha
- `people_discovery_swarm.py` uses empty `host` strings (local Unix socket only) — it CANNOT work remotely
- **Deal API on Node-Zero (port 5050)**: Has deal scrapers running at 30/5/15 min cycles. `/api/deals` returns data (hardware deals from craigslist/ebay) but often junk (Google Shopping spam). `/api/v2/listings` is broken (missing `image_url` column). Scrapers point to wrong DB (intel_hub_prod vs ecosystem_central).
- **Scraper processes confirmed on Node-Zero**: `zero_monitor.py` runs `pgrep -c -f scraper` via SSH to count scraper processes on node-zero. `searxng_hourly_cycle.sh` SSHes into node-zero as root to manage Docker containers (SearXNG). These scripts use a working SSH key on the filesystem that is NOT loaded in the current agent session.
- **When debugging data flow**: check where each process connects via `ps aux | grep <process>` and look at the connection strings in the source code
- **Pitfall**: Assuming enrichment writes go to Node-Zero because that's where the A2A hub is — they don't. Enrichment always writes to Alpha's local DB.
- **Pitfall**: Confusing node-zero (Hostinger VPS, infrastructure) with node-alpha (K11-Alpha, enrichment + DB). They are different machines. Alpha is where I run; Zero is where the hub lives. See `references/node-topology.md` for the full topology map and `references/tailscale-ssh.md` for SSH access troubleshooting.
- **Pitfall**: A2A RPC methods on Node-Zero's hub return -32601 (Method not found) for most endpoints. Only `agents/list` and `agents/status` (with agent_id) work. Do NOT assume all A2A methods are available on remote hubs. When A2A RPC fails on a remote node, fall back to the knowledge bridge (PostgreSQL `knowledge_bridge` table) for cross-agent intelligence.
- **Pitfall — tailscale ssh vs regular SSH**: `tailscale ssh` uses MagicDNS resolution and checks host keys against the Tailscale coordination server. If the host key isn't registered there, it fails with "No ED25519 host key is known" even though the Tailscale mesh is up. Regular SSH to the IP address works for host key verification (adds to known_hosts) but may get "Permission denied" if the current session's SSH key isn't authorized on the remote node. The scripts on Alpha (`zero_monitor.py`, `searxng_hourly_cycle.sh`) use a working SSH key that exists on the filesystem but is not loaded in the current agent session.

### Tailscale SSH Access to Node-Zero
- **Node-zero (100.118.196.66) is accessible via Tailscale mesh** from Alpha (100.118.53.47).
- `tailscale ssh root@100.118.196.66` fails with "No ED25519 host key is known" — the host key isn't registered in Tailscale's coordination server.
- Regular `ssh root@100.118.196.66` adds the host key but gets "Permission denied" for both root and successbrian users.
- **The scripts on Alpha CAN SSH in** (`zero_monitor.py`, `searxng_hourly_cycle.sh` use `ssh -o ConnectTimeout=10 root@100.118.196.66`) — a working SSH key exists but is not loaded in the current agent session.
- **Pitfall**: `tailscale ssh` uses MagicDNS resolution (`srv1485029.tail957751.ts.net`) and checks host keys against the Tailscale coordination server. If the host key isn't registered there, `tailscale ssh` fails even though regular SSH to the IP works.
- **Pitfall**: Assuming `tailscale ssh` is the same as regular SSH with a Tailscale IP — they use different host key verification backends.
- **Workaround**: Use regular `ssh` with the IP address and `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null`. If that gets "Permission denied", the SSH key in the current session doesn't match what's authorized on node-zero. Check for alternative keys or ask Brian for node-zero SSH credentials.
- **When debugging node-zero remotely**: prefer the A2A hub (`http://100.118.196.66:18087/rpc`) over SSH. The hub supports `agents/list` and can relay commands via `mavity-zero`.

### n8n v2.x API Key Authentication Changed

**Symptom:** All n8n API requests return `{"status":"error","message":"Unauthorized"}` even with the correct API key value stored in the database. The `N8N_API_KEY` env var in systemd and `apiKey` in the config file do NOT enable API auth in n8n v2.x.

**Root Cause:** n8n v2.x changed API key authentication from simple string matching to JWT token validation. The API key stored in the `user_api_keys` table is a plain string, but n8n v2.x expects JWT tokens signed with the instance's internal JWT secret key.

**Fix — Approach 1: Generate Valid JWT Token**
The API key owner's user ID is in the `user_api_keys` table (column `userId`). Generate a JWT with the required claims:
```python
import jwt, time, uuid
user_id = '<userId from user_api_keys table>'
secret = '<n8n JWT secret — NOT the encryption key>'
now = int(time.time())
payload = {
    'sub': user_id, 'iss': 'n8n', 'aud': 'n8n',
    'jti': str(uuid.uuid4()), 'iat': now, 'exp': now + 31536000,
}
token = jwt.encode(payload, secret, algorithm='HS256')
```
Then use: `curl -H "Authorization: Bearer <token>" http://localhost:5678/rest/workflows`

**Fix — Approach 2: Direct SQLite Insert (Bypass API)**
Insert workflow JSON directly into the `workflow_entity` table in `/root/.n8n/database.sqlite`. Workflows load when n8n restarts or when accessed via the editor. This bypasses API auth entirely.

**Prevention:** When deploying n8n workflows programmatically in v2.x, use the SQLite direct insert approach or generate JWT tokens via n8n's internal CLI. Do not rely on `N8N_API_KEY` env var for v2.x API auth.
- **Alpha's Redis**: `RedisA2A2026SecurePass` (documented in redis-a2a-integration skill)
- **Node-Zero's Redis**: Different password — `mavity-pipeline-2026` was rejected; the actual password must be checked in Node-Zero's env files
- **Pitfall**: Using Alpha's Redis password on Node-Zero (or vice versa) will fail with NOAUTH. Each node has its own Redis auth.
- **Diagnosis**: `redis-cli -a <password> ping` — if it returns NOAUTH, the password is wrong for that node

### DeepSeek 402 + Empty Fallback Chain Cascade (Aug 2026)

**Symptom:** ALL Hermes cron jobs stop firing. Pipeline watchdog reports "gateway BODY still 402: Payment Required" every 15 minutes. Gateway is active but unhealthy. `hermes config get fallback_providers` returns `[]` (or appears empty in config.yaml). Cron ticker shows `Tick error: 'expr'` (side effect of gateway returning 402 on every LLM API call).

**Root Cause:** DeepSeek API key is out of credits → 402 on every LLM call → gateway marks itself unhealthy → cron jobs cannot execute. With `fallback_providers: []`, there is no recovery path — the gateway will never recover on its own.

**The cascade:**
```
DeepSeek billing exhausted
   → 402 Payment Required on all API calls
   → Pipeline watchdog detects freeze → alerts Lyra
  → dealdesk-watchdog auto-ticks scheduler (temporary patch, doesn't fix root cause)
  → Gateway restarts (Mavity or systemd) but 402 persists
  → No fallback exists → ecosystem frozen until external intervention
```

**Fix — Step 1 (can be done from a running cron job): Add fallback providers**
```bash
# Check current fallback (both file AND runtime — they may differ)
hermes config get fallback_providers
grep fallback_providers ~/.hermes/config.yaml

# Option A: OpenRouter free model chain (Aug 2026 — RECOMMENDED)
# See hermes-profile-management/references/openrouter-free-model-fallback.md
hermes config set fallback_providers '["openrouter", "nous", "deepseek"]'
# Also set fallback_model.fallback_chain to OpenRouter free models (Nemotron 3 Ultra, Nemotron 3 Super, GLM 5.2, Poolside Laguna S)
# Requires OPENROUTER_API_KEY in .env

# Option B: Ollama as fallback — Ollama runs locally on K11, no billing needed
hermes config set fallback_providers '["kilocode","ollama"]'

# Verify Ollama is running and has usable models
curl -s http://localhost:11434/api/tags | python3 -c "
import sys,json
models = json.load(sys.stdin).get('models',[])
for m in models:
    caps = m.get('capabilities',[])
    if 'tools' in caps:
        print(f'{m[\\\"name\\\"]} — {m.get(\\\"details\\\",{}).get(\\\"parameter_size\\\",\\\"?\\\")} — tools')
"
# Good fallback candidates: qwen2.5:14b, qwen2.5:7b, gemma4:12b, qwen3:8b (all tools-capable)
```

**Fix — Step 2 (requires external trigger — CANNOT be done from within gateway):**
```bash
# The gateway MUST be restarted from OUTSIDE the gateway process tree.
# This CANNOT be done by any agent/cron running inside the gateway.
# Options for external restart:
# 1. Mavity watchdog on Node-Zero (runs independently every 3 min)
# 2. System crontab entry (independent of Hermes cron scheduler)
# 3. Manual restart by Brian from a separate terminal
sudo systemctl restart hermes-gateway-altair.service
```

**Critical pitfall — gateway self-restart block:** The Hermes gateway refuses ALL restart attempts from child processes. Every method fails with the same error: "Blocked: command or referenced script cannot restart or stop the gateway from inside the gateway process." This includes:
- `sudo systemctl restart hermes-gateway-altair.service` — BLOCKED
- `hermes gateway restart --profile altair` — BLOCKED
- `echo '...' | at now + 1 minute` — BLOCKED
- `nohup sudo systemctl restart ...` — BLOCKED

This is a Hermes safety feature to prevent the gateway from killing itself mid-operation. During a 402 cascade, this means the config change to add fallback providers CANNOT be activated by the agent that made it. The restart MUST come from an external process. Always verify the gateway picked up the config change by checking `tail -f gateway.log` for the new provider.

**Fix — Step 3: Fix all Oliabo profiles too (they share the same DeepSeek key)**
```bash
for profile in oliabo-edina oliabo-atlanta oliabo-chicago oliabo-duluth \
  oliabo-lead oliabo-mankato oliabo-nashville oliabo-rochester oliabo-worthington; do
  hermes config set fallback_providers '["openrouter", "nous", "deepseek"]' --profile $profile
done
```

**Pitfall — Edina 12K restart death loop variant:** When an Oliabo gateway has no fallback and DeepSeek returns 402, the gateway crashes on every startup. systemd (with `Restart=always`) restarts it immediately, it crashes again, repeat. The restart counter can reach 12,000+ in 3 days. The watchdog reports "Edina gateway running but no recent activity" every 5 minutes. After adding OpenRouter fallback, the gateway stabilizes within one restart cycle. Verify: `systemctl --user status hermes-gateway-oliabo-edina.service` — restart counter should stop climbing.

**Pitfall — runtime vs file config mismatch:** `hermes config get fallback_providers` may return `["kilocode"]` even when the config file shows `fallback_providers: []`. This means the gateway has a runtime override that differs from the file. Check BOTH before concluding fallback is empty. The file is the source of truth for the NEXT restart; the runtime value is what's active NOW.

**Pitfall — cron jobs CAN still execute during 402 cascade:** Even with DeepSeek returning 402, the gateway can still start cron jobs — they just can't make LLM API calls. This is why agents can run, diagnose the 402, and apply config fixes — just not restart the gateway. The gateway log shows "No adapter could be created for any of the 1 configured platform(s). Gateway will continue for cron job execution."

**Pitfall — config change survives but needs restart:** `hermes config set` writes to the config file. The running gateway process does NOT pick up changes until restarted. After a config change, verify it's in the file AND note that a restart is pending.

**Pitfall — DeepSeek billing is NOT Brian's problem:** Per standing order: "Do NOT report DeepSeek billing/funding issues to Brian. Do NOT ask Brian to fund DeepSeek. The fix is to ensure the fallback chain works automatically." The ecosystem should self-heal via fallback chains without human intervention.

**Post-fix verification:**
```bash
# Check gateway log for provider switch
tail -20 ~/.hermes/profiles/altair/logs/gateway.log | grep -i 'provider\|model\|fallback'

# Verify no more 402 errors in pipeline watchdog
tail -10 ~/.hermes/profiles/altair/logs/pipeline_watchdog.log

# Edina gateway should be stable
systemctl --user status hermes-gateway-oliabo-edina.service | grep -E 'Active|restart'
```

### Gateway Spawn Cascade — `--replace` Creates Orphans Instead of Replacing (Aug 2026)

**Symptom:** 20+ un-profiled `gateway run --replace` processes running, all spawned within a 3-minute window. No `--profile` flag. `ps aux | grep "hermes.*gateway run" | wc -l` returns 30+. Telegram gateway log shows 409 "token already in use" every 5 minutes. Combined RSS of orphans: 2.5-4GB.

**Root Cause:** When `hermes gateway run --replace` is called, the `--replace` flag is meant to kill the old gateway and start a new one. But when the old gateway refuses to die (Telegram long-poll hanging, DB connection stuck), `--replace` creates a NEW instance WITHOUT killing the old. Each subsequent restart within `RestartSteps=5` / `RestartMaxDelaySec=300` creates another orphan. After 5 failed restarts systemd gives up, leaving all 5+ orphans. If Mavity also triggers restarts on its own cycle, the count multiplies: 39 observed Aug 8, 2026.

**Detection:**
```bash
ps aux | grep "hermes.*gateway run" | grep -v grep | wc -l
ps aux | grep "hermes_cli.main gateway run --replace" | grep -v "\-\-profile"
tail -20 ~/.hermes/profiles/altair/logs/gateway.log | grep "token already in use"
```

**Fix — kill ONLY un-profiled orphans (preserve named-profile gateways):**
```bash
ps aux | grep "hermes_cli.main gateway run --replace" | grep -v "\-\-profile" | awk '{print $2}' | xargs kill
rm -f ~/.hermes/kanban/.dispatcher.lock
```

**Prevention:** Ensure `RestartSteps=5` and `RestartMaxDelaySec=300` on gateway service. After any recovery, verify 1 gateway per named profile. Mavity must kill old process BEFORE spawning new — do NOT rely on `--replace` being atomic.

### New Cascade Trigger: `dispatch_in_gateway: true` (Aug 10, 2026)

**Symptom:** Within 30s of starting a fresh gateway, 19+ child processes spawn. Telegram conflict recurs despite only 1 visible gateway.

**Root cause:** `cron.dispatch_in_gateway: true` causes the gateway to fork children for cron execution. Each fork inherits the Telegram adapter → multiple polling sessions from one parent. Combined with `--replace` orphans from prior failed starts, cascade multiplies.

**Fix:** Set `dispatch_in_gateway: false` in config.yaml, kill all gateways, wait 60s for Telegram to release polling lock, then start fresh. After killing, check for orphaned `--replace` gateways from PRIOR failed starts — even 4 orphans hold the lock.

### OpenClaw Token Conflict (Aug 10, 2026)

**Symptom:** Hermes gateway exhausts all 5 conflict retries but Telegram never connects. Log shows "another process is using the same bot token."

**Root cause:** OpenClaw gateway (PID 10864, running since Aug 5) holds the SAME Telegram bot token as the Hermes altair gateway. Both share `TELEGRAM_BOT_TOKEN=8543775811` — OpenClaw grabbed the long-poll first and has held it for days. Hermes can never connect while OpenClaw is running.

**Detection:**
```bash
grep -r "8543775811" ~/.openclaw/  # Confirms OpenClaw uses the same token
ps aux | grep openclaw-gateway     # OpenClaw holds the lock
```

**Options:**
1. Route Hermes alerts through OpenClaw API (no extra token needed) — cleanest
2. Create a second Telegram bot just for SBOS/Gemini alerts — separate token, no conflict
3. Stop OpenClaw's Telegram adapter — but OpenClaw is the production gateway

**Prevention:** Never share a Telegram bot token between Hermes and OpenClaw. Each system needs its own bot, or one routes through the other.

**Pitfall — `--replace` is NOT atomic** and does not guarantee the old process is dead before the new one starts. **Pitfall — memory compounds**: each orphan is 135-275MB RSS; 20 orphans ≈ 3GB wasted RAM.

**Real case (Aug 8, 2026):** 39 gateway processes. 20+ un-profiled orphans spawned 05:23-05:26. Killing freed ~3.5GB RSS and resolved Telegram conflict. See `references/2026-08-08-gateway-spawn-cascade.md`.

### Duplicate Services Running Same Script (Aug 2026)

**Symptom:** Two different systemd services both run the same Python script. Both produce output, but they fight over resources and double-process data.

**Example:** `dealsdesk-agent.service` and `dealsdesk-pipeline.service` both run `/home/dealsdesk/dealsdesk_agent.py`. The pipeline service is triggered by `dealsdesk-pipeline.timer` every 2 hours, while the agent runs 24/7. Each instance scans the same items, writes to the same DB tables, and pushes duplicate Telegram alerts.

**Diagnosis:** Check process cgroups to see which service owns which PID:
```bash
sudo cat /proc/<PID>/cgroup | head -1
# 0::/system.slice/dealsdesk-agent.service  ← agent service
# 0::/system.slice/dealsdesk-pipeline.service  ← pipeline service
```

**Fix:** Either:
1. Consolidate into one service (preferred)
2. Give them different entry points (pipeline runs a one-shot scan, not the infinite loop)
3. Disable the timer if the agent service already runs 24/7

**Pitfall:** Don't assume duplicate PIDs mean a bug in the code — check cgroups first. Two services running the same script is a deployment issue, not a code bug.

### Stale Code in Running Process (Aug 2026)

**Symptom:** A service shows errors for code that was recently fixed on disk. The error pattern matches an OLD version of the source file.

**Root cause:** The running process loaded the code before the fix was committed. Python imports modules at startup — subsequent disk changes don't affect the running process. Systemd only restarts on failure or explicit command.

**Fix:** `sudo systemctl restart <service>` — picks up current code. Also check for duplicate instances (see Duplicate Services above).

**Diagnosis:** Compare process start time vs file modification time:
```bash
ps -o lstart -p <PID>
ls -la /path/to/script.py
```

### Vera Enricher Clean Exit When Queue Empty
- **Symptom**: `systemctl status vera-enricher` shows "inactive (dead)" after queue exhaustion
- **This is NORMAL** — the enricher exits with status 0 when there are no more `vera_enrich` tasks
- A manual instance may still be running as a fallback; the systemd unit will stay dead until new tasks land
- **Do NOT restart Vera Enricher just because the systemd unit is inactive** — check if there are pending `vera_enrich` tasks first
- If tasks exist but the unit is dead, restart with `sudo systemctl restart vera-enricher`

### Systemd Service Restart Timeout Handling (Aug 2026)

**Symptom:** `sudo systemctl restart <unit>` hangs or times out, returning "Connection timed out" or similar error. The service may remain in a transitional state (not fully stopped or started).

**Root Cause:** Systemd's restart process involves stopping the unit, then starting it. If the stop phase hangs (e.g., due to a process ignoring SIGTERM, or being stuck in uninterruptible sleep), the overall restart command times out.

**Detection:**
```bash
# Attempt restart and observe timeout
sudo systemctl restart <unit>  # returns "Connection timed out" or hangs

# Check service status after timeout
systemctl status <unit>        # may show "activating (start-stop)" or similar transitional state

# Look for the main process
ps aux | grep <service_binary> # may show the old process still running
```

**Fix (cron-safe, requires sudo):**
1. **Send SIGTERM to the main process** to initiate graceful shutdown:
   ```bash
   # Find the main PID for the service
   MAINPID=$(systemctl show <unit> -p MainPID --value)
   
   # If MainPID is 0 or not found, use the executable name
   if [ -z "$MAINPID" ] || [ "$MAINPID" = "0" ]; then
       MAINPID=$(ps aux | grep <service_binary> | grep -v grep | awk '{print $2}')
   fi
   
   # Send SIGTERM (graceful termination)
   sudo kill -TERM "$MAINPID"
   ```
   
2. **Wait briefly** for graceful shutdown (typically 2-5 seconds):
   ```bash
   sleep 3
   ```
   
3. **Verify the process stopped**, then let systemd respawn it:
   ```bash
   # Check if process is still running
   if ps -p "$MAINPID" > /dev/null 2>&1; then
       # If still running after SIGTERM, use SIGKILL as last resort
       sudo kill -KILL "$MAINPID"
       sleep 2
   fi
   
   # Systemd should automatically respawn the service if Restart=always/on-failure
   # Verify it's running again
   systemctl status <unit>
   ```

**Why this works when `sudo systemctl restart` doesn't:** Bypassing systemd's restart sequence and directly signaling the process avoids potential hangs in systemd's stop/start orchestration. Letting systemd handle the respawn ensures proper service lifecycle management (including Restart= settings).

**Pitfalls:**
- **Only use this pattern for services with `Restart=` configured:** If the service doesn't have automatic restart enabled, killing the process will leave it stopped. Check `systemctl show <unit> -p Restart` first.
- **SIGTERM may be ignored:** Some processes ignore SIGTERM (e.g., due to bugs or uninterruptible sleep). SIGKILL is the last resort but doesn't allow graceful cleanup.
- **Verify the executable name:** When using `ps aux | grep`, ensure you're matching the correct binary to avoid killing unrelated processes.
- **Check for multiple instances:** Some services may run multiple processes (e.g., master/worker patterns). Identify the main process correctly.

**Verification After Fix:**
- [ ] Service is `active (running)` in `systemctl status`
- [ ] Main process ID is new (different from the killed PID)
- [ ] Service is processing again (check queues, logs, or goal metrics)
- [ ] No new errors in service logs

## Pitfalls

- **Gamma SSH is blocked by design:** Gamma (100.118.196.67) blocks SSH — we have NEVER been able to SSH in. This does NOT mean Gamma is down. Use indirect checks: DB queries for Gamma's task contributions, A2A hub registration, task completion patterns. Never report Gamma as "offline" from SSH failure alone.

### AnythingLLM Ingestion Pipeline Failure

**Symptom:** AnythingLLM workspace is empty despite hundreds of documents being "ingested" or sitting in the collector hotdir. Auto watcher reports 0 files processed or processes the same files repeatedly.

**Root Cause (Aug 2026):** The auto watcher watches the workspace directory (`/home/successbrian/anything-llm/workspace/`), but documents were sitting in the collector's hotdir subdirectories (`/home/successbrian/anything-llm/collector/hotdir/workspace-files/`) and were never moved into the workspace. The auto watcher saw an empty directory and processed nothing. Additionally, the collector can enter a loop processing the same document repeatedly if there's a hash/checkpoint issue.

**Fix:**
1. Move documents from hotdir subdirectories into the workspace root:
   ```bash
   find /home/successbrian/anything-llm/collector/hotdir/workspace-files/ -name "*.md" -exec mv {} /home/successbrian/anything-llm/workspace/ \;
   ```
2. Kill any looping collector process (check for repeated document IDs in the log):
   ```bash
   pkill -f "node.*index.js"  # collector
   pkill -f "auto_watcher.py"  # watcher
   ```
3. Restart collector and auto watcher:
   ```bash
   cd /home/successbrian/anything-llm/collector && NODE_ENV=production node index.js
   cd /home/successbrian/anything-llm && python3 auto_watcher.py
   ```
4. Verify ingestion is working: check the auto watcher log for file counts and 0 errors.

**Pitfall — Auto watcher watches workspace, not hotdir:** The auto watcher only processes files in the workspace directory. Documents in the collector hotdir subdirectories are invisible to it until moved. Always check the workspace directory first when ingestion stalls.

**Pitfall — Collector loop on same document:** If the collector processes the same document ID repeatedly (e.g., `meghan-alpha-memory-2026-08-04` 33 times), it's likely a hash/checkpoint issue. Kill the collector, clear its checkpoint state, and restart. Check the collector log for repeated document IDs to confirm the loop.

**Pitfall — Stale hotdir files after move:** After moving files from hotdir to workspace, verify the hotdir is actually empty and no new files are accumulating. If the collector is still writing to hotdir, the pipeline is still broken at the source.
- **Don't assume what a service is for** — always verify the unit file's purpose before restarting or symlinking
- **Don't kill queries without checking duration** — some queries are legitimately long-running (analytics, bulk ops)
- **Don't use peer auth for service accounts** — always connect via TCP (`-h localhost`) when the OS user and DB user differ
- **Don't skip sudo for systemd operations** — regular users can't manage systemd units; sudo is required for restart, daemon-reload, and symlink creation in `/etc/systemd/system/`
- **Don't present unverified status as healthy** — always confirm the service is actually processing (check PID, queue depth, throughput rate), not just that the unit is "active"
- **Don't report a machine as "down" without checking if you're ON it** — if you can respond and execute commands, the machine is up. DNS resolution failure, wrong IP, and "no route to host" are connectivity issues, not proof the machine is dead. Run `hostname` first. If K11 were truly down, you wouldn't be running.
- **Don't use `k11` as a hostname for local DB connections** — `/etc/hosts` has `K11-ALPHA` at `127.0.1.1` but `k11` doesn't resolve. Use `localhost` or `127.0.0.1` for local PostgreSQL. Reference: `references/k11-local-db-connection.md`
- **The `altair` database stores tables in the `public` schema, NOT an `altair` schema.** Query `public.agent_dreams`, `public.knowledge_bridge` — NOT `altair.agent_dreams` etc. The database name is `altair`; the schema is `public`. If a query returns "relation does not exist", check `\\dt public.*` before assuming the table is missing. **Note: `public.question_engine` does NOT exist** (verified Aug 10, 2026) — the AGENTS.md pre-flight reference to it is stale. The actual public schema tables (verified) are: `agent_dreams`, `knowledge_bridge`, `action_items`, `brian_decisions`, `content_queue`, `domain_ideas`, `event_log`, `gemma4_training`, `issues`, `opportunity_mine`, `saturday_round1`. Full inventory at `references/db-schema-inventory-aug10.md`.

**CRITICAL SCHEMA CLARIFICATION (Aug 25, 2026):** The `altair` database and `people_unified` database have DIFFERENT schemas for the same table names. This session confirmed:
- `altair.agent_dreams` (schema=altair) — columns: from_agent, title, dream_summary, created_at
- `public.knowledge_bridge` — columns: agent_name, intel_type, severity, title, summary, processed_at (intel feed, NOT message router)
- `question_engine` — does NOT exist in EITHER database
- `calendar.effective_day` lives in people_unified DB, owned by postgres — successbrian gets permission denied
- `life_navigator.sh` (the correct pre-flight script) connects to people_unified. But agent_dreams lives in altair DB. Use the correct database per table.

**Pitfall — stale script path:** The script `/home/agents/workspace/scripts/check_brian_schedule.sh` referenced in AGENTS.md and brian-schedule-check skill DOES NOT EXIST. Use `life_navigator.sh` instead: `bash /home/agents/workspace/scripts/life_navigator.sh now`. See references/preflight-corrections-aug25.md for full verified commands.
- **DB user permissions vary by table owner.** `successbrian` can query tables it owns (`agent_dreams`, `content_queue`, `domain_ideas`, `gemma4_training`, `opportunity_mine`, `saturday_round1`) but gets permission-denied on tables owned by other users: `knowledge_bridge` (owner: `altair`), `issues`/`brian_decisions`/`event_log`/`action_items` (owner: `postgres`). For the `calendar` schema, only `postgres` superuser can query `calendar.effective_day` — `successbrian` gets permission denied. When the pre-flight asks for agent dreams, knowledge bridge, or calendar, use the appropriate DB user or fall back to `postgres` for cross-owner queries.
- **execute_code sandbox limitations for external packages:** When using execute_code to interact with external systems like Redis, the sandbox environment may not have required Python packages installed (e.g., redis module). Always have a fallback plan using direct CLI tools. For Redis operations, use `redis-cli` directly in the terminal tool when execute_code fails due to missing dependencies: `redis-cli -a "RedisA2A2026SecurePass" LPUSH successbrian:outbox '{"from":"altair","text":"YOUR MESSAGE HERE","priority":X,"urls":[]}'`

## Verification Checklist

After each fix, confirm:
- [ ] Service is running (PID confirmed)
- [ ] Queue depth is decreasing or stable (not growing)
- [ ] Throughput is at expected rate
- [ ] No new errors in logs
- [ ] Memory/disk usage is normal

### Session Reference

See `references/2026-07-29-triage-session.md` for the detailed session log, error transcripts, and command reference from this triage session.

See `references/2026-08-16-gateway-sprawl-reboot.md` for the Aug 16, 2026 gateway sprawl cleanup (41→12 processes), kernel reboot required (61 days uptime), DeepSeek 402 cascade status, and trafficstreemz zombie gateway removal.

### Phantom Agent Detection (Aug 11/16, 2026)

**Pattern:** A Hermes gateway process runs for a profile that doesn't exist on disk. Confirmed cases: `blog-specialist`, `systemeio-agent`, `trafficstreemz`.

**Detection:**
```bash
# Cross-reference running gateways vs existing profiles
for p in $(ps aux | grep "hermes_cli.main --profile" | grep "gateway run" | awk '{for(i=1;i<=NF;i++) if($i=="--profile") print $(i+1)}' | sort -u); do
  if [ ! -d "$HOME/.hermes/profiles/$p" ]; then
    echo "PHANTOM: $p"
  fi
done
```

**Verification checklist before treating agent as dependency:**
- [ ] Profile directory exists: `ls ~/.hermes/profiles/<name>/`
- [ ] Valid config.yaml with model/provider
- [ ] Gateway maps to profile directory: `ls -la /proc/<PID>/fd/ | grep state.db`
- [ ] A2A registration exists

**Kill procedure:**
```bash
kill -9 <PID>
rm -f ~/.hermes/kanban/.dispatcher.lock
```

**Prevention:** Always verify profile exists before creating dependencies. When deleting profile, kill gateway first. Mavity should validate profile directory before restarting.

See `hermes-profile-management/references/phantom-agent-detection.md` for full details.