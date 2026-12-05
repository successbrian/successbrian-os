# Ecosystem Analysis Format Reference — Aug 31 2026

## Canonical Outbox Schema (ecosystem_central.public.successbrian_outbox)

```
Columns: id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at
Notable: NO sent_at, NO read_at — delivery confirmed by telegram_message_id NOT NULL
```

**Critical mapping errors that caused wrong DB/wrong column:**
- `successbrian_outbox` lives in `ecosystem_central` (NOT `leads_db`)
- Meghan's agent label is `meghan-alpha` (NOT `meghan`) — 27,824 rows in outbox vs `meghan` with 2,766
- `sent_at` does NOT exist — delivery tracked via `telegram_message_id` (non-null = delivered)

## Verified Table Locations (Aug 31 2026)

| Table | Database | Schema |
|-------|----------|--------|
| `successbrian_outbox` | `ecosystem_central` | `public` |
| `marketplace_listings` | `ecosystem_central` | `public` |
| `deal_pipeline` | `ecosystem_central` | `dealsdesk` |
| `grading_queue` | `ecosystem_central` | `public` |
| `people.people` | `people_unified` | `people` |
| `lead_scraper.oliabo_leads` | `leads_db` | `lead_scraper` |

## Known Active Agent Labels in Outbox

```
meghan-alpha:  27,824 rows (primary Meghan)
meghan:         2,766 rows (legacy/shadow?)
logbeagle:      1,461
altair:           703
lyra:             529
sbos-watcher:     202
dealsdesk:        109
```

## jawa.gg Poisoning Status (Aug 31 2026)

Still active — not yet excluded:
- 85 new jawa.gg listings today (avg market_value ~$170, 16.67% bug multiplier)
- 4,113 jawa.gg entries with NULL excluded_reason (pass through grading engine)
- `excluded_reason` IS populated for some — the grading engine DOES check it
- Key poison values: `placeholder_market_value_16.67_pct_bug` (728 rows), `placeholder_16.67pct_discount_poison` (292), `rejected_tier_active_pairing` (272), `zero_title_high_price_poison` (101)
- `deal_score` and `flip_score` columns exist — grading uses these

## AnythingLLM Port Discovery

- Process: Node.js (PID 15691) on port 3000
- API ping: `curl http://127.0.0.1:3000/api/ping` → `{"online":true}`
- Frontend: port 3001 (different route)
- Service names: `anythingllm-collector.service`, `anythingllm-server.service`, `anythingllm-weekly-restart.timer`
- Not accessible via `ss -tlnp | grep anythingllm` — grep for `node` or port number

## System Load Normal Ranges

- Load average 34+ is normal when people enrichment is running
- 2 ollama instances (128% + 93% CPU) driving most load
- 8 concurrent `memory_writer` processes in people_unified (normal under load)
- RAM headroom: 71GB available (71Gi / 90Gi total)
- Disk: 305GB free at 83% usage — log truncation available without sudo for user-owned logs

## Valid Priority Values for successbrian_outbox

```
priority = 1  → issues/alerts (fire, critical)
priority = 2  → updates/status (healthy, routine)
priority = 3  → questions (Brian's input needed)
```

## DealsDesk Pipeline Sources (marketplace_listings.source)

```
ebay_typo_sniper  — typo sniper scraper
eBay Browse API    — eBay browse API
ebay               — general eBay scraper
jawa.gg            — ⚠️ POISONED — do not trust market_value
craigslist         — craigslist scraper
```

## Redis Outbox Queue

- Key: `successbrian:outbox`
- Push: `redis-cli lpush successbrian:outbox JSON`
- Current depth: 5 messages (after this cycle's pushes)
- NO pending messages visible from altair perspective

## A2A Hub

- 19 agents registered
- URL: `http://100.118.196.66:18087`
- `agents/list` method works; `message.fetch` returned "Method not found" in Aug 31 analysis
- Pending messages count shown but fetch API not accessible from altair gateway context

## DealsDesk Production Signals (Aug 31 2026)

| Metric | Healthy | Actual | Signal |
|--------|---------|--------|--------|
| eBay finds/24h | >100 | 5 | **CRASHED** (vs 522 on Aug 29) |
| flip_items total | >0 | 0 | Zero flips ever recorded |
| deal_pipeline SOLD/WON/ACQUIRED | >0 | 0 | Pipeline stuck at SCRAPPED/GRADED |
| marketplace_listings new/24h | >50 | 5 | Scraper idle or broken |

**Last DealsDesk outbox message**: check `MAX(created_at)` for `agent='dealsdesk'`. If >4h stale, pipeline wedge confirmed.

## Verified DB Reality (Aug 31 2026)

- `leads_db` is **test-only**: contains only `test_emails` and `test_people`. All production queries must target `ecosystem_central`.
- `flip_items` = 0 rows total (zero flips ever).
- `flip_deals` has no `stage` column — do not query `stage='sold'`.
- `deal_pipeline` status values: `SCRAPPED`, `GRADED` only. No `SOLD`/`WON`/`ACQUIRED` rows exist.
