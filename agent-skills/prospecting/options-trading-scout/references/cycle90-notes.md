# Cycle 90 Notes — Aug 27, 2026

## Result
- **11 clean net-new** (DB people 1983 → 2003, emails 1960 → 1980, IDs 270043814–270044131).
  11 clean verified (primary_email set + non-invalid status; 10 already flipped to 'enriched'
  by the live enrichment loop within seconds — do NOT verify via status='new').
- **9 invalidated post-review** (machine-hostname + org/brand + name-dup + multi-email-dup).

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search (8 angles) + curated-list re-sweep.
- Search: `ibkr options api` p3 (0), `schwab options api` p3 (0), `options greeks dashboard` p1 (30),
  `vanna charm options` p1 (17), `gamma exposure options` p3 (30), `covered call bot` p2 (0),
  `wheel strategy options` p2 (30), `option chain api` p2 (30).
- Curated clones: wilsonfreitas/awesome-quant, wangzhe3224/awesome-systematic-trading,
  joelowj/awesome-algorithmic-trading, cbailes/awesome-deep-trading,
  grananqvist/Awesome-Quant-Machine-Learning-Trading, Dragonlogesh/Awesome-Trading-Algorithm,
  EternaHybridExchange/awesome-mcp-trading.
- 142 repos → 140 cloned → 381 raw candidates → 211 fresh → 20 inserted → 11 clean after review.

## Clean net-new (11)
Severin Spagnola (severin.spagnola@sjsu.edu, spagnola-analytics/options-research),
Aiqing Shi (aiqing.shi@outlook.com, OASans/OptionGEX),
Sreejith Rajeevan (r.sreejithtoo@gmail.com, srajeevan/gex_trading),
David Newnes (david.newnes@gmail.com, dsnewnes/polygon-gamma-dashboard),
Nikola Pikula (np@pl3cap.com, pikki622/gex-analytics),
Mohammad Shahzaib (shahzaibzaidi0@gmail.com, SyedMohShahZaidi1998/Dynamic-Hedging-Gamma-Scalping-with-Volatility-Forecasting),
Mohammad Javad Nazari (javadhonom@gmail.com, Javadhonom/Fetch-Option-Chain-from-Derive),
Benny Thadikaran (tbenny05@yahoo.com, Akash9078/option-chain-dashboard),
Sahil Parekh (sahil.parekh@hotmail.com, Akash9078/option-chain-dashboard),
Dlin Rafaat (dlin.rafaat@hotmail.com, DlinRafaat/thetachart),
Sudipta Bhattacharya (sudipta6891@gmail.com, sudipta6891/OC-Chain-System-ver-01).

## Invalidated (9)
- Machine-hostname emails (3): Adithya Sharma (adithya@adithyas-macbook-air-3.local),
  Alfie Collier (alfiecollier@alfies-macbook-neo.local), Elena Hs (elena_nael@macbookair.router.wind).
- Corporate name-dup (1): Mahesh Nagamalla (mahesh.nagamalla@salesforce.com) — already in DB as
  person 263171942 <mnagamalla@gmail.com> (cycle 89 had flagged him as email-dup).
- Org/brand garbage (3): Skew Labs, Disclosed Capitol, Baby Blue Viper — all from awesome-quant re-sweep.
- Name-dup dot/underscore (1): Dhruv Rambhia (dhruv.rambhia@outlook.com) — already in DB as
  person 269251260 <dhruv_rambhia@outlook.com>.
- Multi-email same-person (1): Sahil Parekh <sahil.parekh@konsultera.in> — corporate dup of his
  hotmail row; kept personal email only.

## Key findings / pitfalls (NEW — cycle 90)
1. **Machine-hostname TLDs slip through the drain script's `is_valid_email`.** `.local`, `.lan`,
   `.localdomain`, `.wind`, `.home`, `.internal`, `.router`, `.host`, `.box` domains HAVE a dot,
   so the old `if "." not in domain` guard never caught them. The cycle-89 note claiming
   "machine-hostname emails correctly filtered by is_valid_email" was WRONG — those emails only got
   filtered when a harvest-side domain guard existed; this cycle's fresh harvest.py had no guard.
   **FIXED:** added a machine-TLD set + hostname-signal tokens (macbook/mac-mini/macpro/pop-os/
   fritz.box/terrordome/router.) to `is_valid_email`.
2. **`DELETE FROM people.emails` is a hard fail — the connection dies mid-transaction** (FATAL:
   terminating connection due to administrator command, CONTEXT: `FOR KEY SHARE` on
   `people.pipelines.email_id`). Use `UPDATE people.emails SET validation_status='invalid'` +
   `UPDATE people.people SET status='invalid'` instead (instant, no FK scan). Confirmed cycle 90.
   (`people.emails` has no `status` column — the neutralize column is `validation_status`.)
3. **awesome-quant re-sweep re-surfaces recurring org/brand garbage** (Disclosed Capitol, Foundry
   Net, Haji Ryoto, Lux Algo) — these were flagged "add to harvest blocklist" in cycle 85 but never
   actually added to `BLOCKED_NAMES`. **FIXED:** added all 4 + Skew Labs + Baby Blue Viper.
4. **Multi-email same-person (dot vs underscore) name-dup:** Dhruv Rambhia appeared with
   `dhruv.rambhia@outlook.com` (already in DB as `dhruv_rambhia@outlook.com`). Email `IN()` dedup
   misses this (different string). Source-scoped name backstop is still the only defense.
5. **salesforce.com corporate email** slipped through (Mahesh Nagamalla) — added to BLOCKED_DOMAINS.

## Next cycle
- `ibkr options api`/`schwab options api` p3+ are DRAINED (0 repos) — stop mining.
- `covered call bot` p2 = 0 — drained. `wheel strategy options` p2 + `option chain api` p2 +
  `gamma exposure options` p3 still yield (~30 repos each) but ~50%+ dup.
- awesome-quant re-sweep still accrues fresh contributors but requires heavy org/brand post-review.
- Fresh frontier: `vanna charm options` p1 (17 repos, low-mined) + `options greeks dashboard` p1
  (rotate greek: rho, vega, vanna) + deeper `option chain api`/`wheel strategy options` p3+.
