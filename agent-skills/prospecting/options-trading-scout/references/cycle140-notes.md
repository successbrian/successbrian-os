# Cycle 140 — Sep 02 2026 (cron)

**Net-new:** 7 (5 auto + 2 manual).
**Total options-scout people:** 2,914 → 2,921.

## Method
- Window `pushed:>2026-09-02T07:00:00Z` (past cycle 139's last insert ~06:55 UTC), 19 angles, sort=updated.
- 120 fresh repos → 60 raw candidates → shallow clone (`--depth 1`) + OWNER-login profile recovery.
- `drain_netnew_reserves.py` → `fresh=22 inserting=5`.

## Clean inserts (7)
| id | Name | Email | Repo | How |
|----|------|-------|------|-----|
| 287442299 | Sahil Sharma | sahilsharma2005tech@hmail.com | sahilsharma2005tech/alpaca-ai-trading-system | auto |
| 287442300 | Faith Ndinda | faithdinda08@gmail.com | FaithNdindaCode/Quant-finance | auto |
| 287442301 | Tom Gray | tomgray291@gmail.com | tomg291/Historical-Pricing-App | auto |
| 287442302 | Pratyush Singh | singhpratyush1805@gmail.com | PratyushSingh1805/Option-Pricing-Greeks-Volatility-Analytics | auto |
| 287442303 | Luc Baxmann-Renard | luc.baxmannrenard@gmail.com | lucbaxmannrenard-coder/vol-surfaces | auto |
| 287442351 | Aditya Pandit | batmanpandit2005@gmail.com | aayien-IITI/fractional-black-scholes | manual (repo-filter false negative) |
| 287442352 | Tushal Sharma | tushalsharmagzb00@gmail.com | Darkshadow0001boss/TARK | manual (single-token name, email local-part unambiguous) |

## Learnings

1. **Repo-whitelist FALSE NEGATIVE on hyphenated `black-scholes` (fixed this cycle).** The
   whitelist had NO `black-scholes`/`blackscholes`/`black scholes` token, so
   `aayien-IITI/fractional-black-scholes` (empty description) was SKIPped as `SKIP repo` even
   though it is unambiguously a Black-Scholes options-pricing repo. Same class as the cycle Sep 01
   `lumibot` general-framework false negative, but here the fix is SAFE and specific (Black-Scholes
   is options-only). **Added `"black-scholes","blackscholes","black scholes"` to the whitelist in
   `drain_netnew_reserves.py`.** Verify with `verify_drain_functions.py` (all PASS). Note the
   `\bblack-scholes\b` word-boundary pattern DOES match the hyphenated form inside
   `fractional-black-scholes` (boundaries at `-b` and `s<end>`).

2. **OWNER-login profile recovery applied (cycle 139 fix) — still secondarily rate-limited.** The
   harvest now queries the repo OWNER login (`full_name.split("/")[0]`) for profile names, not the
   git author name (wrong-person bug fixed in cycle 139). But `GET /users/{login}` returned 403
   (secondary limit) for most of the ~30 single-token lookups this cycle, so most single-token
   handles still fell through to email local-part recovery (which found zero new clean names — the
   handles were initials-only or brand tokens). The fresh-push pool remains dominated by
   single-token/anonymous accounts.

3. **Concatenated-local-part recovery still the highest-yield manual path.** `Tushal`
   <tushalsharmagzb00@gmail.com> → "Tushal Sharma" (drop `gzb00` suffix). Repo `TARK` desc
   ("AI-powered options trading agent") confirmed relevance. Same class as cycle 122/131/139.

4. **Minor data-quality note (no action):** `sahilsharma2005tech@hmail.com` — `hmail.com` is a
   real registered domain (resolves to AWS IPs) but is an unusual freemail; possibly a typo'd
   `gmail.com` in the user's git config. Kept as-is (valid format, real person); flag for
   enrichment fit-check rather than `status='bad'`.

## Pool saturation (unchanged)
120 fresh repos → 60 raw → 22 fresh emails → 7 net-new (32% of fresh). Same single-digit yield as
cycles 134–139. `github-actions[bot]` / `dependabot[bot]` / `users.noreply.github.com` identities
continue to dominate the fresh-pushed pool. The two manual recoveries (Aditya Pandit, Tushal
Sharma) were the marginal yield this cycle.
