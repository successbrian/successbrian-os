# Fresh-Cycle Aug 28 2026 — Targeted GitHub Commit-Eamil Harvest

## Yield
- **14 clean net-new** options-trading prospects (100% personal-email coverage after @okg.com corporate block)
- DB: 2263 → 2277 (options-scout); emails 2245+? → +17 (14 primary + 3 secondary merges)
- IDs inserted: 275160466–275160479 (14 contiguous)
- 3 same-person secondary-email merges (Boya Chiou, Artur Ostrega ×2)
- 1 DB-dup correctly skipped (Gábor Lipták / `gliptak@gmail.com` already in DB from prior cycle)
- 0 false-positives (no post-review invalidations)

## Method
`git clone` is broken in cron mode (`could not read Username for 'https://github.com': terminal prompts disabled` — credential helper issue, GIT_TERMINAL_PROMPT=0 + `git -c credential.helper=` both fail). **Used the GitHub commits API (`per_page=100`, 2 pages) instead of clone** for all repos — same author pool for small/medium repos.

### Targeted fresh repos (NOT mined cycles 1-100)
Sourced via GitHub search API on `options greeks` / `deribit` / `options analytics` / `options trading bot` + curated high-star lists.

| Repo | Stars | Prospect(s) inserted |
|------|-------|---------------------|
| `rahuljoshi44/GraphVega` | 296★ | Rahul Joshi, Qiang Zhang, Rohan Deshpande, Dmitri Farkov (Gábor Lipták — dup) |
| `boyac/pyOptionPricing` | 318★ | Boya Chiou (boya.chiou + chinawhitewhy secondary) |
| `OptionsnPython/Option-strategies-backtesting-in-Python` | 177★ | Anjana Gupta |
| `schepal/deribit_data_collector` | 74★ | Sam Chepal (deribit options-chain data) |
| `pengjin2/Derbit-Volatility-Visulization` | 84★ | Peng Jin |
| `gabrielepompa88/pyBlackScholesAnalytics` | 126★ | Gabriele Pompa |
| `pattertj/LoopTrader` | 128★ | Tyler Patterson |
| `yeahrb/CEX-Option-Futures-Crypto-...-Bot` | 487★ | Artur Ostrega (3 emails → 1 person + 2 secondary), Tomohiro Nishimura, Michael Slone |
| `okx/agent-trade-kit` | 415★ | BLOCKED (Zhibin Zhang, Shaolong Wang @ okg.com — corporate) |

## Skill Health Note: Filter-Reuse Bug in `options_scout_improved.py` (NEW — cycle 101)

SKILL.md (~line 330) states the harvest scripts "reuse all filter functions via `importlib` in the harvest script so a single edit propagates to both" (drain + harvest). **This is FALSE for `options_scout_improved.py`** — it DUPLICATES `is_valid_email`, `normalize_name`, and `is_options_relevant` instead of importing them from `drain_netnew_reserves`. Consequence: filter edits applied to `drain_netnew_reserves.py` (e.g. the `okg.com` block, `BAD_NAME_TOKENS`, word-boundary whitelist regex) do **not** propagate to the improved harvest script — a future session using improved.py alone would silently ingest garbage the drain script would reject. **Action:** `scripts/fresh_harvest_freshrepos.py` (added this cycle) implements the correct pattern — it `import drain_netnew_reserves as D` and reuses the canonical filters. Recommend refactoring `options_scout_improved.py` to import from `drain_netnew_reserves`, or deprecating it in favor of `fresh_harvest_freshrepos.py`. Also: improved.py's `extract_authors_from_commits` uses `per_page=30` with NO page pagination — misses lead contributors on high-author repos; fresh_harvest uses `per_page=100` × 2 pages.

## Key Decision: Block @okg.com corporate domain
The `okx/agent-trade-kit` repo yielded two `@okg.com` emails (OKX Group employee channel, not personal trader email). Per the **cycle-87/90 pattern** (block newly-encountered corporate domains in `BLOCKED_DOMAINS`), added `"okg.com"` to `drain_netnew_reserves.py` BLOCKED_DOMAINS and excluded the 2 candidates pre-insert. The `verify_drain_functions.py` suite (31 checks) passes post-patch (exit 0), confirming `is_valid_email('zhibin.zhang@okg.com') → False`.

**Rationale**: the proven highest-yield angle targets *individual practitioners with personal emails* (gmail/personal-domain). Finance-adjacent corp small-startups (solve.ch / seda.xyz / genfin.ai from cycle 80) are exceptions because the "corp" email IS the founder's personal business address; a major exchange's `@okg.com` employee email is not a personal-trader outreach target.

## Verification (Phase 3 — STABLE invariants)
- `count(*) people WHERE id BETWEEN 275160466 AND 275160479` = 14 ✓
- `tags @> ARRAY['options_trading']` = 14 ✓
- `primary_email IS NOT NULL` = 14 ✓
- `count(*) emails WHERE person_id BETWEEN ...` = 17 (14 primary + 3 secondary) ✓
- `primary_email ~ '@(microsoft|robinhood|polygon|seda|google|apple|okg|anthropic)\.'` = 0 ✓
- `verify_drain_functions.py` → 31/31 PASS, exit 0 ✓
- Status: `new` (enrichment-loop cron processes these on next cycle — stable invariant; do NOT assert on status flip per cycle-85 pitfall)

## Next Cycle Recommendations
1. **GitHub commits API ≥ clone** in this cron environment — clone is broken (credential prompt); API `per_page=100` + pagination captures full author pool for repos up to ~200 authors.
2. **Tastytrade SDK ecosystem re-mine** — cycle 100 yielded 42% from `tastyware/tastytrade`; contributors accrue each release.
3. **DeFi options protocols** (Opyn, Lyra, Hegic, Dopex, Premia) — next fresh frontier; filter to personal emails only (most protocol-team emails are corporate).
4. **Language diversification** (Go/Rust/C++ options libs) — under-mined vs Python saturation.
5. **Re-mine `awesome-quant`** every cycle — accrues contributors fastest (skill §104).
