# Cycle 136 — Sep 02 2026 (cron)

**Net-new:** 1 (Oluwadamilola Oladunni, `oluwadamilola.oladunni001@gmail.com`, PegBitStudio/kink)
**Total options-scout people:** 2,899

## Method
- Time-qualified `pushed:>2026-09-01T22:37:52Z` search (10 angles) → 59 repos
- Dedup against harvested repo list: 2 already mined, 55 fresh
- Description pre-filter: 30 relevant, 25 skipped (mortgage, security headers, IQ Option bot, energy dashboard, etc.)
- Shallow clone (`--depth 1`) with 8 parallel workers → 7 raw candidates
- `drain_netnew_reserves.py` cap=20 → 1 insert, 6 already-in-DB

## Pool saturation
Confirmed: 6/7 candidates already existed in DB. Consistent with cycles 134–135 trend (0–1 net-new per run).

## Shallow-clone script
Created `/tmp/shallow_harvest_cycle136.py` — search → description pre-filter → shallow clone → drain. Proven pattern; consider folding into skill scripts.

## False positives blocked
- `Matwarped/What-If-Mortgage` — "mortgage repayment options"
- `claudethebest/investing-dashboard` — "BTC strategy lab (grid/Wheel/DCA)"
- `AvailsaPOBot/avalisa-po-bot-v2` — Chrome extension trading assistant
- `spider-rs/spider-example-security-scanner` — security headers scanner

## Bot / placeholder names skipped
- `github-actions[bot]`
- `Sensex OTT Publisher` (generic bot identity)

## Notable skipped candidates
- `Naveen77qwerty/Parallax` — author name single-token `Naveen`, no GitHub profile `name` recovery available (rate-limited)
- `Ricardo` (`ricardogs26/hackathon-alpaca`) — already in DB
- `Ali` (`aliumar521/EdgeFund`) — already in DB

## Source availability
- Reddit/Twitter/YouTube: still network-blocked
- GitHub commit harvesting: only viable source
