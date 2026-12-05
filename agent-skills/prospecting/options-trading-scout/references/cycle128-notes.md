# Cycle 128 — Sep 01 2026 (cron, fourth run of the day)

## Summary
5 clean prospects added. Total options-scout people: 2,856 → 2,861.

## Window
- `pushed:>2026-09-01T05:00:00Z` (same window as cycle 127 Pass A, but broader 16-angle sort=updated sweep surfaced repos cycle 127's 12 Python/strategy angles missed).
- Supplementary sort=stars pass with wheel/covered-call/csp/strangle angles found 2 of the 5.

## Inserted (5)
| ID | Name | Email | Repo | Relevance |
|----|------|-------|------|-----------|
| 284836486 | Kasturi Amruth | amruth2007k@gmail.com | Amruth-143/aegis-alpha | Autonomous AI options trading agent w/ deterministic risk control |
| 284836487 | Michael Vaysman | mvaysman@gmail.com | m-vaysman/options-as-types | Black-Scholes + CRR binomial tree in C# type system |
| 284836488 | Subhashree Sahoo | nilachakra2011@gmail.com | subhashree125/GSIH-Quant-2025 | Hedging strategy, AMM, exotic options solutions |
| 284836489 | Shayaan Kunwar | shayaankunwar@gmail.com | KunwarShayaanAliKhan/Asian-Option-Pricing-Heston | Asian option pricing under Heston (MATLAB) |
| 284836490 | Shivam Verma | shivam.se7en@gmail.com | shivamvermafinance/Strangle_Option_Selling_Strategy | Strangle option-selling strategy |

## Notes
- **Name recoveries:** Michael Vaysman resolved via GitHub profile `name` field (git name `mvGalaxy` 404'd; owner `m-vaysman` → "Michael Vaysman"). Shayaan Kunwar resolved from email local-part `shayaankunwar` → "Shayaan"+"Kunwar" (handle `KunwarShayaanAliKhan` name=null; note the handle implies full name may be "Kunwar Shayaan Ali Khan" — flag for enrichment).
- **Still blocked/no-name (correctly skipped):** `hbchoi0917` (hbchoi90@gmail.com, options analytics repo) — profile name=null again, initials-only local-part `hbchoi`, do NOT fabricate.
- **Bot/brand accounts dominated fresh window (again):** 15/18 supplementary repos committed by `github-actions[bot]` or brand accounts (`noreply@anthropic.com`, `*.local`, `*.users.noreply.github.com`).
- **Already in DB (dedup):** Nilay Toshniwal, Arun Castromin (both net-new-looking but pre-existing in people.emails).
- **New false-positive senses:** `puts`→"advice... clients could only..." (zdoyscher/threat-radar), `sell`→"Fell & Sell" game trainers, `covers`→note-workspace (liminal-cipher/ephemeris). All rejected manually.
- **IP-address emails:** `cevele@192.168.1.130` (private IP, unreachable) — blocked by adding `@\d+\.\d+` IP regex to valid_email.

## Pattern status
Pool still saturated; 5 net-new/cycle is the new normal (cycle 125=3, 126=7, 127=5, 128=5). Shallow-clone + profile `name`-field + email-local-part recovery remain the working pattern. `pushed:`-filtered fresh window is the ONLY yield source.
