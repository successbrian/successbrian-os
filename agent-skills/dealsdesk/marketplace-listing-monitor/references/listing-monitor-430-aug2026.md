# Listing Monitor 4:30am Deployment — Aug 12 2026

**Decision**: Moved from 6am to 4:30am daily to avoid schedule congestion and capture fresh eBay API quota.

## Why 4:30am?

| Factor | 6am (original) | 4:30am (new) | Verdict |
|--------|---------------|--------------|---------|
| **System load** | 4 jobs already running: `master_health_check` (Mon/Tue/Thu/Fri), `daily_report.sh` | Only `listing_activity_monitor_430` | ✅ 4:30am quieter |
| **eBay API quota** | Quota used after overnight accumulation | Fresh at 4:30am (midnight UTC reset = 7pm CDT) | ✅ 4:30am better |
| **Brian's schedule** | After Crew 2 starts (7:30am) + Idemia prep | Before Crew 2 (7:30am), before Idemia (5:30pm) | ✅ 4:30am aligns |
| **Other morning jobs** | MLM intel scout at 8:30am | 4:30am completes well before | ✅ 4:30am safe |

## Architecture Decisions

| Decision | Rationale |
|----------|-----------|
| **Tiered checking** (T1/T2/T3) | Prioritize deal_pipeline (T1 = critical acquisition targets); avoid checking all 1000+ active listings daily |
| **no_agent=True cron** | Script IS the job; no LLM loop = deterministic, idempotent, no token dependence |
| **Dual DB schema additions** (`best_offer_enabled`, `ending_soon`) | Enable change detection without re-querying full listing; stored as boolean flags for O(1) comparison |
| **listing_activity_log** (append-only) | Full audit trail; every re-check recorded regardless of change; supports retroactive analysis |
| **Telegram report format** | Tiered summary (T1 price drops/ends, T2 deals, T3 sample health); actionable at a glance |
| **4:30am over 6am** | 6am had 4 existing cron jobs; 4:30am is slot-free; eBay API quota freshest at 4:30am |

## Implementation Files

| File | Purpose |
|------|---------|
| `/home/dealsdesk/listing_activity_monitor.py` | Core monitor module (Python, 31K chars, verified compile) |
| `/home/dealsdesk/.hermes/.env` | eBay creds + Telegram bot token (same pattern as dealsdesk_agent.py) |
| `/etc/cron.d/` | Hermes cron system; job `listing_activity_monitor_430` schedule `30 4 * * *` |
| `/home/dealsdesk/listing_activity_monitor.py` | Mounted at `/home/dealsdesk/listing_activity_monitor.py`; entrypoint `python3 listing_activity_monitor.py` |

## Verification

- ✅ Script compiles without syntax errors (py_compile)
- ✅ DB schema: `best_offer_enabled`, `ending_soon` columns added to `marketplace_listings`
- ✅ DB schema: `listing_activity_log` table created
- ✅ All 8 key functions importable from skill
- ✅ Cron job deployed: `listing_activity_monitor_430`, schedule `30 4 * * *`, deliver `origin`
- ✅ Verification script `/tmp/hermes-verify-listing-monitor.py` passed all 3 test categories

## Change Detection Rules (enforced by `detect_changes()`)

| Change Type | Detection Threshold | Action |
|-------------|--------------------|--------|
| Price drop | `new_price < old_price * 0.95` | UPDATE + alert if T1/T2 |
| Price increase | `new_price > old_price * 1.05` | UPDATE only |
| Ended (eBay) | `itemEndDate < NOW()` via API | SET status='ended', alert |
| Removed (CL) | HTML contains "deleted"/"flagged"/"expired" | SET status='removed', alert |
| Best Offer gained | `BEST_OFFER` in buyingOptions & was `false` before | Flag for negotiation |
| Best Offer lost | `BEST_OFFER` removed from buyingOptions | Note in log |
| Condition change | `condition` field differs | UPDATE + log |

## Integration Points

- **deal_pipeline**: `external_listing_id` = `marketplace_listings.source_id` (verified: format `v1|{itemId}|{variation}`)
- **procurement-pipeline**: price changes feed `pricing_history` and `procurement_targets.current_market`
- **dealsdesk_agent.py**: reuses Telegram alerting, eBay auth loading, DB connection patterns
- **ebay_price_monitor.py**: reuses price ceiling logic, Browse API patterns

## Pitfalls (session-learned)

1. **eBay source_id parsing**: Format `v1|{itemId}|{variation}` — extract itemId for `/item/{itemId}`. Variation suffix `0` means no variation.
2. **Craigslist rate limiting**: No API — strict 1 req/sec. Use `time.sleep(1)` between requests in batch.
3. **APPROVED enum value missing**: `deal_status` enum only has `DISCOVERED, GRADED, ACQUIRED, LISTED, SOLD, SETTLED, SCRAPPED` — do NOT reference `APPROVED`.
4. **Telegram token env**: Check both `~/.hermes/.env` and `/home/successbrian/.hermes/.env` following `dealsdesk_agent.py` pattern.
5. **PG user for DDL**: Use `postgres` superuser for ALTER TABLE / CREATE TABLE; `memory_writer` for application writes.
6. **Idempotency**: `ON CONFLICT` upserts in `marketplace_listings`; `listing_activity_log` is append-only (never DELETE).

## Session Context

- **Date**: August 12, 2026
- **User**: Brian (technical hardware expert, 2x DL380 Gen8 owners, DealsDesk power user)
- **Schedule conflict**: 6am already had 4 cron jobs (master_health_check x3 + daily_report); moved to 4:30am
- **Model switches during session**: deepseek-v4-pro → nvidia/nemotron-3-ultra-550b-a55b:free → nvidia/nemotron-3.5-lightning:free → deepseek-v4-pro
- **Hardware correction**: 2x DL380 Gen8 with 2 GPUs + 128GB RAM each; NO DL360s; GPU models TBD for inference planning
- **Key decision**: 4:30am daily check approved over 6am to avoid schedule congestion