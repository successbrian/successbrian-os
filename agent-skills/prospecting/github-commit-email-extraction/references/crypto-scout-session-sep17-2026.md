# Crypto Scout Session — Sep 17 2026

## Platform Status (confirmed this session)
- Reddit: ❌ DEAD (403 permanent)
- Twitter/X: ❌ DEAD (401/404 permanent)
- YouTube: ⚠️ SATURATED (40+ channels scraped, ~10% yield, 0 net-new after 15+ checks)
- HN Algolia: ❌ DEAD for crypto (0 hits for crypto/bitcoin/ethereum/defi/blockchain queries)
- **ONLY working method: GitHub Search API + clone + git log email extraction**

## Cycle 1 Results
- Search queries: 5 (wallet infra, DAO governance, payments, explorers, trading bots)
- Found: 26 unique repos, cloned 12 (1 skipped: no commits)
- Raw candidates: 79 (from same-email dedup within candidate list)
- DB dedup: 4 truly unique people, 3 net-new
- Inserted: Ben Difrancesco (ben@scopelift.co), Ana Julia Bittencourt (anajuliabit@gmail.com), Pavel Shaura (pavel.shaura@mail.ru)
- Duplicate merged: "Ana Julia" + "Ana Julia Bittencourt" shared email → merged via FK-safe pattern

## Cycle 2 Results (Adjacent Categories)
- Search queries: 5 (crypto payments, DAO snapshot, index rebalancing, lightning node, MEV searcher)
- Found: 8 repos, cloned 7 (1 failed: no commits)
- New: Tony Giorgio (tonygiorgio@protonmail.com) — only net-new from this cycle
- Already in DB: Jose Storopoli, Paul Miller, John Cantrell (deduped by email)

## Post-Session Totals
- people.people (source='crypto-scout'): 3,076 (was 3,072)
- people.emails (source='crypto-scout'): 3,048 (was 3,041)
- Net new this session: 4 people (3 truly fresh), 7 emails

## Key Issues Encountered & Fixed
1. **Duplicate person records with shared email**: Two records for "Ana Julia"/"Ana Julia Bittencourt" both linked to anajuliabit@gmail.com. Fixed by deleting email from duplicate first, then deleting person record.
2. **Pipeline script duplicate candidates**: Same email appearing from multiple repos → 79 raw candidates but only 4 unique. Fixed by `seen_emails` set in script.
3. **Rate limit**: 39/60 → 23/60 → 14/60 across two cycles (~1hr reset between cycles).