# Cycle 120 — Aug 31 2026 (cron, 10:32 AM): very-fresh window pass

**Result:** 7 net-new inserted (6 clean + 1 bad-flagged). DB 2,765 → 2,772.

## What ran

Two-pass shallow-clone harvest over repos pushed in the last ~3 days:

- **Pass 1** (`pushed:>2026-08-28`, `sort=stars`, 10 angles): 123 repos → 28 candidates → **1 fresh**
  insert (Muhammad Ibraheem Ashraf). 27/28 were already in DB — the `sort=stars` window
  overlaps heavily with cycle 119's `pushed:>2026-08-25 sort=stars` pass.
- **Pass 2** (`pushed:>2026-08-30`, `sort=updated`, 12 angles incl. "options screener",
  "covered call screener", "unusual options activity", "options flow"): 111 repos → 23
  candidates → **6 fresh** inserts.

The `pushed:>2026-08-30 sort=updated` window was the productive one — it captured repos pushed
*after* cycle 119 ran (this morning). Confirms the rule: each cycle must advance the `pushed:`
window beyond the prior cycle's, and `sort=updated` on a very-narrow window beats `sort=stars`
once the star-ranked pool is drained.

## Clean prospects (6)

Muhammad Ibraheem Ashraf (ibrahimjatt1313@gmail.com), Nick Simonetti (nbsimonetti@gmail.com),
Vu Trinh (txv103.work@gmail.com), Matteo Ortolani (matteo.ortolani@student.uclouvain.be),
Anton Ngan (anton.an.ngan@gmail.com), Valentin Vonroten (valentin.vonroten@gmail.com).

## Bad-flagged (1)

Najiat Islam Rishad (najiyatislam2004@gmail.com) — repo `munshi-rishad/Java-CoffeeShopBillingManagementSystem`
(Java coffee-shop billing app). Description contained "multiple **payment options**" — the
`\boptions\b` whitelist token matched. NOT options trading.

## Fixes applied

- Added `"payment option"`, `"payment-option"`, `"delivery option"`, `"delivery-option"` to the
  `is_repo_relevant` blacklist in `drain_netnew_reserves.py` (prevents the "payment options"
  false-positive class).
- Cleaned combining diacritics on `Vũ Trịnh` → `Vu Trinh` post-insert (the drain script's
  `normalize_name` does NFKD but does NOT strip combining marks — same known gap as cycle 113/118).

## Resilience note

`git clone --depth 1` intermittently times out (>30s) on some fresh repos (e.g.
`shivam61/nifty-options-backtester`). The harvest script now wraps `shallow_author` in
try/except TimeoutExpired and persists candidate + repo-list JSON incrementally so a mid-run
crash loses nothing and re-runs resume without re-searching.
