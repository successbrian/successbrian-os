# Procurement Checkpoint — September 17, 2026

## Context

Brian in Crew 2 (WFH) until 3:30 PM, then Idemia shift.

## Live Pricing Confirmed (Sep 17, GMKtec.com)

| Component | Sale Price | Regular | Status |
|-----------|------------|---------|--------|
| GMKtec K12 barebone (Ryzen 7 H255, 780M) | **$359.99** | $559.99 | Price increase banner ACTIVE — sale could end any time |
| GMKtec EVO-X1 32GB/1TB (890M) | **$1,149.99** | $1,399.99 | No change |
| GMKtec M6 Ultra barebone (760M) | **$269.99** | $399.99 | No change |

**Key change from Aug 8**: K12 dropped from $379.99 → $359.99 ($20 decrease). Price increase banner still active.

## DDR5 SODIMM (eBay Sidebar, Live Sep 17)

All DDR5 SODIMMs mixed: ~873+ listings total
- 64GB module count: **only 32 listings** (critically scarce)
- Price distribution: 226 listings at $900-1000, 536 at $1000-1500
- New: 847 items, Used: 34 items
- **128GB (2x64GB)**: $1,349.99 (Crucial), no used market

## Scenario Calculator Results

**Wave 1: 2x K12 at ~$1,100/pair → FAIL**
- Reality: $359.99 + $850-920 = ~$1,210-1,280/machine
- Pair = $2,420-2,560 (118-133% over target)
- Verdict: DDR5 SODIMM cost alone exceeds half the budget

**Wave 2: 2x K12 at ~$250/machine → FAIL**
- Reality: K12 floor is $359.99 (sale price)
- Verdict: Impossible — never been reachable at $250

**FIREBAT MN56 at $550 → FAIL**
- Zero listings on any channel (confirmed Sep 2026)
- Verdict: Off-market permanently

**EVO-X1 Pivot: 2x EVO-X1 at $1,149.99 → RECOMMENDED**
- Total: $2,300 for 2 machines (vs $2,420+ for 2x K12+64GB)
- 33% better GPU (890M 16CU vs 780M 12CU), 1TB NVMe included
- No DDR5 SODIMM dependency, no market volatility exposure

## DB Updates (Sep 17)

- 6 price_reference rows inserted with today's timestamps
- K12 updated: $379.99 → $359.99
- All stale entries flagged (40-day-old entries from Aug 8 confirmed stale per 30-day rule)
- Second_brain entry written: procurement analysis with all findings
- Knowledge bridge entry broadcast to fleet

## GMKtec K12 URL Issue

- Direct product URL `/products/gmktec-k12-mini-pc-amd-ryzen-7-h255` returns 404
- Product IS listed at `/collections/mini-pc` for $359.99
- Always navigate to collection page first, then click through
