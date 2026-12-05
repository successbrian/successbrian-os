# Cycle 72 (Aug 24, 2026) — Retail + local-vol/sabr fresh search

**Result: 10 clean net-new** (DB people 1465 → 1476, emails 1441 → 1452; 1 of the 11
inserts was a duplicate corrected to status='invalid').

10 fresh angles (`thetagang`, `theta gang options`, `wheel strategy options`,
`covered call options`, `cash secured put`, `option chain analysis`,
`options backtest`, `spx options trading`, `local volatility model`, `sabr model`)
× p1 (12 repos each) → ~100 repos → `--depth 100` clone → 102 author-emails →
41 already-in-DB (email IN) → 61 net-new → post-review → 11 inserted (10 clean + 1 dup).

## 10 clean net-new inserted
Michael Bacotti (michaelbacotti@gmail.com, trading-journal-rebuild),
Shivam Gupta (shivamguptanit@gmail.com, nifty-options-backtester),
Kyrylo Panashenko (kyrylopanashenko.work@gmail.com, btc-options-backtester),
Charles O'Brien (charles.a.obrien@outlook.com, Options-Strike-Calculator),
Manav Sannappanavar (msannappanavar123@gmail.com, Volatility-Surface-Calibration),
Ulrik Deichsel (ulrik.deichsel@gmail.com, CryoBacktester),
Govind Malpani (gnmalpani2002@gmail.com, Options-Pricing-Volatility-Engine),
Norah Csaki (norah.csaki@gmail.com, spx-volatility-regime),
Jack Snyder (jacksnyder060705@gmail.com, gamma-blast),
Vikas Sharma (jnv2252@gmail.com, PgcBacktest).

## NEW PITFALL — `+tag` email stripping collision (the dup that slipped through)
`tyson.a.silver+gh@protonmail.com` passed email IN() dedup as net-new, but I stripped
the `+gh` to the canonical `tyson.a.silver@protonmail.com` — which was ALREADY in DB
for an existing "Tyson Silver" (id 263171940). Result: inserted a duplicate person.
**Fix:** (a) dedup BOTH the raw `+tag` email AND the stripped canonical; (b) ALWAYS run
source-scoped name dedup as a backstop even when email IN() says net-new — the name
check is what caught it. (c) Never strip `+tag`/`+gh` suffixes before dedup.

## NEW PITFALL (re-confirmed cycle 33) — DELETE from people.emails kills connection
`DELETE FROM people.emails WHERE id=...` fires `FOR KEY SHARE` check on
`people.pipelines.email_id` (no index → slow) → `statement_timeout` → "terminating
connection due to administrator command" → whole txn rolls back. **Do NOT delete.**
Cleanup a dup via: `UPDATE people.people SET status='invalid' WHERE id=<dup>` +
`UPDATE people.emails SET email='<original +tag variant>' WHERE id=<dup_email_id>`.

## Observation — enrichment loop is LIVE
Within ~2 min of insert, 8 of 10 'new' people flipped to status='no_contact_found'
(MSV/enrichment cron actively processing options-scout leads). Charles O'Brien still
'new' at check time. Pipeline is keeping pace with scout output.

## Next cycle recommendations
- Retail thetagang/wheel/covered-call now ~40% dup (only 61 net-new from 102 authors).
- Rotate to: `poor man's covered call`, `iron condor`, `0dte options`, `delta hedging`,
  `vega`, `theta decay`, `options flow`/`unusual options activity`, `gamma exposure`
  retail angles; quant p3+ (`heston calibration`, `short rate model`, `sabr calibration`).
- Re-check the ~51 rejected/ambiguous candidates for handle-to-name recovery
  (gusmckinney→Gus McKinney already used; leehall707→Lee Hall, wgmmarco, denisgregor2
  were already-in-DB on email IN()).
