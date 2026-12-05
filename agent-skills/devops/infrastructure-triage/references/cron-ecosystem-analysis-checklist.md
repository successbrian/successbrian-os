# Cron-Style Ecosystem Analysis Checklist

Reference for the :30-past-the-hour autonomous ecosystem snapshot pattern. Use when Altair (or any VP) is asked to deliver a periodic infrastructure + DB + delivery check without user interaction.

## Pre-flight: discover real credentials before any DB query

Don't guess at the PG user. Read `/home/successbrian/.pgpass` first — it's the canonical source and the only thing that survives a fresh-shell session.

Known read-only combos from the pgpass file (verified Sep 3 2026):

| Host | Port | DB | User | Password |
|---|---|---|---|---|
| 127.0.0.1 | 5432 | ecosystem_central | memory_writer | `Mem0ry_Wr1t3!2026` |
| 127.0.0.1 | 5432 | people_unified | memory_writer | `Mem0ry_Wr1t3!2026` |
| 127.0.0.1 | 5432 | lead_scraper | memory_writer | `Mem0ry_Wr1t3!2026` |
| 100.118.53.47 | 5432 | ecosystem_central | successbrian | `Succe55Brian!2026` |

`psql -U ecosystem` will silently fail with `role "ecosystem" does not exist` — don't waste a turn debugging the wrong user.

## Schema discovery: don't assume the table lives where you think

`ecosystem_central` has BOTH `dealsdesk.*` schema (47 tables — builds, accounts, contacts) AND `public.*` schema (marketplace_listings, deals, flip_pipeline_deals, etc.). When a table name errors as "does not exist":

```sql
SELECT table_schema, table_name FROM information_schema.tables
WHERE table_name ILIKE '%<keyword>%' ORDER BY 1, 2;
```

Example from this session: I queried `dealsdesk.marketplace_listings` (does not exist) — the real table is `public.marketplace_listings`.

## Outbox verification pattern

To check if delivery is working:

1. Query `successbrian_outbox` for the last 24h, grouped by agent.
2. Check `telegram_message_id IS NOT NULL` ratio = delivery rate.
3. Cross-check against `journalctl -u successbrian-svc` for the latest `Delivered msg_id=...` line.

Healthy state: 100% delivered, monotonic `msg_id` increment, no gaps > 1h.

## AnythingLLM is on port 8081, not 3001

`http://127.0.0.1:3001/` returns 000 (connection refused). The real endpoint is `http://127.0.0.1:8081/`. Before claiming AnythingLLM is down, `ss -tlnp` to find the actual listener port.

## Outbox queue: two keys, only one is real

`KEYS *` in Redis will show BOTH:
- `successbrian:outbox` — real, what successbrian-svc reads
- `successbrain:outbox` — typo, possibly orphaned/test, ignore

Verify by reading the svc source:
```bash
grep OUTBOX_KEY /home/successbrian/.local/bin/successbrian-svc
```

## DealsDesk eBay quota exhaustion — DO NOT restart the service

eBay Browse API has a hard daily cap. When exhausted, the API returns HTTP 429 with `errorId 2001`. The agent's guard sets `_ebay_daily_exhausted_until = next_utc_midnight_epoch` and short-circuits ALL searches.

**Pitfall: do not restart dealsdesk-agent to "fix" this.** The agent will:
1. Lose 2.5h of startup overhead (the cycle timer re-init).
2. Re-hit the same 429 on first eBay call.
3. Set the same exhausted_until timestamp.

**Correct action: wait.** The next scan cycle (15 min interval) will see `now > exhausted_until` after UTC midnight and resume automatically. The current `_ebay_daily_exhausted_until` set at 00:36 UTC Sep 3 expires at 00:00 UTC Sep 4 — within ~24h of exhaustion event.

Diagnostic check:
```bash
journalctl -u dealsdesk-agent --since "2 hours ago" --no-pager -q | grep -E "QUOTA|errorId|RATE"
```

If quota resets don't restore access, the eBay OAuth client itself may need re-issuance at developer.ebay.com — escalate to Brian, don't try to rotate the secret yourself.

## Stuck-pipeline diagnostic

`dealsdesk.deal_pipeline` has stages `new → verified → purchased → flipped → archived`. If rows are stuck in `new` past 7 days, `deal_decision_engine` (called inside `scan_cycle`) isn't auto-promoting. Verify:

```sql
SELECT stage, COUNT(*), MAX(updated_at), NOW() - MAX(updated_at) AS age
FROM dealsdesk.deal_pipeline
GROUP BY stage
ORDER BY age DESC;
```

Common cause: `execute_pending_decisions()` from `deal_decision_engine` only runs on a happy-path cycle. If 0 new findings flow for days, the engine has no new evidence to score and stays idle. This is a side-effect of the eBay quota exhaustion, not a separate bug.

Don't force-promote to `verified` without Brian's call — the engine's BUY recommendation depends on real market data, not stale snapshots.

## High-load baseline

K11-Alpha load average sits at 30-40 under normal operation (MSV scraper fleet = 20 msv-scraper@N instances + 8 verified-msv-scraper@N + 4 msv-firefox@N). Load 35 is healthy, NOT a problem. Only treat load as a signal if it doubles or sticks at >60 for >1h.

## Resource thresholds

| Resource | Healthy | Watch | Action |
|---|---|---|---|
| Disk `/` | <80% | 80-90% | Clean `/tmp`, old logs |
| Disk `/` | >90% | — | Stop, escalate |
| RAM used | <50% | 50-75% | Normal MSV load |
| Load avg (5m) | <50 | 50-70 | Investigate, but may be MSV |
| Load avg (5m) | >70 | — | Check for runaway scraper |

## Push to Brian: 3-message cadence

When delivering a cron analysis, push to `successbrian:outbox` as 3 separate LPUSHes:

1. **Priority 2** — full status report (🟢🟡🔴 traffic light summary)
2. **Priority 3** — first question (most important decision point)
3. **Priority 3** — second question (next decision point)

The successbrian-svc consumes messages very fast (LLEN drops 0 within seconds). Don't batch — push individually so Brian can reply to each.

## Report shape (Brian's preference)

Brian wants **signal, not data**. Structure:

- 🟢 GREEN (N): list each working system in 1 line
- 🟡 AMBER (N): each with root cause + ETA to resolve
- 🔴 RED (N): only when on fire
- 💾 Resources: 1 line table
- 🛠 Fixes applied: "None this cycle" or 1-line summary
- 📤 Pushed: 3 lines (status, Q1, Q2)
- 🎯 Top decision: 1 line, the single most important ask

Total length: ~30 lines. Anything longer and Brian tunes out.

## What NOT to do

- Don't restart healthy services "to verify" — adds restart cost, can disrupt active cycles.
- Don't try to fix quota/auth issues without Brian's authorization (eBay key, DeepSeek balance).
- Don't send 5+ questions in one cron cycle — Brian can't answer all of them and ignores the rest.
- Don't claim a fix is applied when it isn't — Brian calls out false claims.
