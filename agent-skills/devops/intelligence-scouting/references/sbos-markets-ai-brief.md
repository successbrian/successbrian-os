# SBOS Markets+AI Brief Reference
Session-built and verified on Sep 2, 2026.

## What was built

- `sbos_daily_markets_ai_brief.py`: daily CoinGecko price/trending pull, Reddit hot-title flavor, intel_inbox AI-signal scan, allocation commentary, markdown brief to `/home/successbrian/here-now/daily-markets-ai-brief-YYYY-MM-DD.md`.
- `sbos_portfolio_evaluator.py`: paper allocation snapshot for $100 across 5 buckets; writes `portfolio_holdings` + `portfolio_allocations`.
- Hermes cron: 8:00am brief, 8:30am evaluator. Verified via `hermes cron list`.

## Verified behavior

- CoinGecko `simple/price` returns BTC, ETH, ADA, KAS, BNB, SOL, DOGE, LTC with `usd_24h_change`.
- CoinGecko `search/trending` returns coin objects with `item.name/symbol/market_cap_rank`.
- CoinGecko `search?query=texit` resolves TEXITcoin TXC.
- Reddit `r/<sub>/hot.json?limit=6` is optional flavor; many subs 404/429. Brief must tolerate empty output.
- `public.market_intelligence` columns: `discovery_id`, `topic`, `discovered_sku`, `implied_market_value`, `source_url`, `raw_claim`, `confidence_score`, `status`, `reviewed_by`, `reviewed_at`, `discovered_at`.
- `public.knowledge_bridge` columns: `id`, `source_agent`, `target_agent`, `message`, `urgency`, `created_at`, `read_at`, `read_count`, `last_read_by`.

## Cron verification pattern

- Hermes cron registry is authoritative. Do not verify script-based jobs via system `crontab -l`; use `hermes cron list` and grep for job name + schedule.
- Duplicate job cleanup: when duplicate cron jobs are created, remove by job_id with `cronjob(action='remove', job_id=...)`, then re-verify with `hermes cron list`.

## Brian’s trading mandate (Sep 2)

- $100 live across forex/crypto/options/stocks.
- Allocation: 50% BTC, 25% ETH-side, 10% KAS, 10% ADA, 5% Altair choice.
- ETH thesis: ETH structurally weak; KAS/SOL/ADA capture relative value. ETH/BTC break below 0.028 is the watch trigger.
- Texit Coin included; merge-mined with DOGE/LTC.
- No broker credentials present. Execution blocked until Brian picks platform + account type/funding preference.
