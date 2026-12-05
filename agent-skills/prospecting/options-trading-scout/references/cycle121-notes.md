# Cycle 121 — Aug 31 2026 (cron, 12:33 PM CDT): very-fresh time-qualified window

**Result:** 12 inserted, 3 flagged `bad`, **9 clean net-new**. DB 2,772 → 2,784.

## What ran

Two shallow-clone passes over the very-fresh window:

- **Pass 1** (`pushed:>2026-08-31T15:00:00Z`, 14 angles): 15 candidates → 4 clean inserts.
- **Pass 2** (`pushed:>2026-08-31T00:00:00Z`, 16 fresh angles incl. "option chain",
  "black scholes", "volatility surface", "delta hedging", "options data"): 32 candidates
  → 8 inserts (3 later flagged bad).

## Clean prospects (9)

Ander Bi (ander.ib.bi@gmail.com, alpaca-vrp-engine), Aaron Vivadelli (aaron.vivadelli@gmail.com,
muthur-trading-agent), Tejas Galande (tejasgalande906@gmail.com, QuantForge), Laith Masri
(laith.masri@gmail.com, cpp-options-pricer), Pratyush Prakhar (pratyushp010@gmail.com, Kinyu),
Akshaya Varada (akshaya.varada31@gmail.com, automated-fva-valuation-pipeline), Ajay Pc
(ajay.pc@gmail.com, crypto-option-chain-web), Allen Wang (allen.l.wang@yale.edu, pythia),
Aaron Cody (aaron@aaroncody.com, alpaca-options-trading-agents).

## Bad-flagged (3)

1. **Dr. Carsten Leue** (carsten.leue@de.ibm.com) — `IBM/fp-go`: Go FUNCTIONAL PROGRAMMING
   library; matched `option` via the FP "Option/Either/Try" monad type. Also a `de.ibm.com`
   subdomain that slipped past the exact-match `ibm.com` block.
2. **Maksim Martianov** (maxmtmn@gmail.com) — `martianoff/gala`: "Scala on Go … Option/Either/Try".
   Same FP-monad false positive.
3. **Bangyan Su** (proverb27515@gmail.com) — `proverb27515/unfi-credit-case-study`: commercial
   credit analysis of UNFI (NYSE). Matched the `credit` whitelist token (which is meant for
   options credit spreads), not corporate debt.

## Fixes applied to drain_netnew_reserves.py

- **Subdomain block gap:** `is_valid_email` now rejects any domain that IS a blocked domain OR
  ends with `.` + a blocked domain (`de.ibm.com` → caught). Same class as vip.qq.com (cycle 106/107).
- **FP-monad false-positive blacklist** in `is_repo_relevant`: `option/either`, `either/try`,
  `option/maybe`, `option type`, `monad`, `monadic`, `fp-ts`, `fp-go`, `functional programming`,
  `sealed types`, `pattern matching`.
- **Corporate-credit blacklist**: `credit analysis`, `credit case`, `commercial credit`,
  `credit rating`, `credit risk` — disambiguates the `credit` whitelist token (options spreads).
- **Hostname-email blocks** in `is_valid_email`: `eduroam`, `dhcp`, `mynetworksettings`
  (caught `cevele@eduroam-int-dhcp-97-11-79.ucl.ac.uk` and `vedantapplemac@mac.mynetworksettings.com`).
- **Brand-token surname block** in `normalize_name`: `engine` (caught "AYT Options Engine").

## Key finding — bare-date pushed: index lag

`pushed:>2026-08-31` (bare date) returns **0** results, but the time-qualified
`pushed:>2026-08-31T15:00:00Z` returns 337 options repos. GitHub's `pushed:` qualifier with a
bare date does NOT mean "pushed today" — it appears to lag the index. ALWAYS use a
time-qualified `pushed:>YYYY-MM-DDTHH:MM:SSZ` filter for the very-fresh window, and advance it
past the prior cycle's run time (cycle 120 ran 15:32 UTC → cycle 121 used 15:00:00Z).

## Note on pipeline health

7 of 9 clean inserts were auto-enriched (status `new`→`enriched`) within minutes of insert —
the enrichment daemon is alive and immediately processing options-scout rows.
