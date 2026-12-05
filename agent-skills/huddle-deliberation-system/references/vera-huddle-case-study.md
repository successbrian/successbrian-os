# Vera Huddle Case Study (Aug 8, 2026)

Case study from the Altair ↔ Vera one-on-one VP huddle. Diagnostic patterns that proved valuable and should be replicated in future infrastructure-heavy huddles.

## Key Diagnostic Patterns

### 1. MSV Dead-Scraper Detection

**Problem:** 12+ MSV scraper instances running for days, consuming CPU. Are they producing anything?

**Detection method:**
```bash
# Check running scrapers
ps aux | grep -i msv | grep -v grep | wc -l

# Check database output
psql -d people_unified -c "SELECT COUNT(*) FROM msv_queue;"  # 0 rows
psql -d people_unified -c "SELECT COUNT(*) FROM msv_results;"  # 0 rows
```

**Verdict:** 12+ processes running, 0 rows in queue, 0 rows in results = **0% success rate**. The scrapers are hitting rate limits/Cloudflare blocks and producing nothing. Kill them immediately.

**Generalizable rule:** For any scraper/worker pipeline, always cross-check process count vs. database output. Zero output with running processes = dead pipeline. Don't trust `ps aux` alone.

### 2. Gateway active_agents:0 vs Independent Workers

**Problem:** `gateway_state.json` showed `active_agents: 0`. At first glance, this looks like the gateway is broken.

**Resolution:** The gateway is an A2A messaging bus, NOT a worker orchestrator. Workers (enricher.py, holehe, scrapers) run independently as standalone processes writing directly to the database. `active_agents: 0` just means no other A2A agent has an open connection right now — normal for idle periods.

**Detection:** Check `gateway_state.json` for `active_agents`, then cross-reference with `ps aux | grep <agent>` to see if workers exist independently. If workers exist but gateway shows 0 agents, the system is healthy — just idle on the A2A side.

**Generalizable rule:** Don't assume gateway = orchestrator. Check gateway type (A2A hub vs. worker manager) before flagging `active_agents: 0` as a problem.

### 3. Enrichment Success Rate Calculation

**Problem:** 3,900/hr throughput. 5.6M pending. Should we FIFO or triage?

**Method:** Query the daily check log to calculate actual enrichment yield:
```
holehe valid:     6,246 / 89,405 = 7.0%
maigret profiles:   977 / 137K+ = 0.7%
```

93% of processed records yield NO enrichment. FIFO through 5.6M means 52+ days of wasted compute on dead ends.

**Generalizable rule:** Before debating FIFO vs triage, always calculate the enrichment success rate. If >50% of records are dead ends, triage by enrichment probability is always correct. The key metric is `valid_enrichments / total_processed`, not raw throughput.

### 4. PG Timeout Avoidance on Large Tables

**Problem:** `SELECT COUNT(*) FROM people.people WHERE msv_date IS NULL` timed out at 10s on a 5.6M-row table.

**Workaround:** Use `pg_stat_user_tables.n_live_tup` for row estimates instead of `COUNT(*)` on unfiltered scans. For filtered counts, ensure the WHERE clause hits an index and add `LIMIT`. The pre-huddle assessment Step 4 (DB tables) should use `n_live_tup` estimates, not full counts.

## Huddle Outcome Summary

- **3 agenda items, all reached consensus** — no escalations needed
- **9 action items** assigned with owners and deadlines
- **4 Brian decisions needed** (API budget, timeline, cron frequency, gateway retention)
- **Key finding:** MSV pipeline at 0% success despite 12+ running instances. Kill order issued.
- **Key finding:** Gateway `active_agents: 0` is normal for idle A2A bus with independent workers

## Report Location

Full report: `/home/successbrian/.hermes/profiles/altair/reports/huddle_altair_vera_2026-08-08.md`
DB session ID: 25 in `ecosystem_central.huddle_sessions`
