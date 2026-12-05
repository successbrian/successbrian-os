# Sep 19, 2026 — GitHub Clone Run Results

## Session Summary
- 9 repo clones processed: aave/aave-v3-core, bitcoin/bitcoin, compound-finance/compound-protocol, curvefi/curve-contract, ensdomains/ens, smartcontractkit/chainlink, trezor/trezor-firmware, Uniswap/v4-core (+ rotki/rotki)
- 108 raw name|email pairs extracted → 161 deduped (already in DB) → 34 new inserts
- 2 YouTube channels added: Crypto Sender, DBS Myanmar
- 1 garbage entry removed: MarcoFalke nonsense
- DB growth: 3,239 → 3,271 people, 3,209 → 3,240 emails (source=crypto-scout)

## Per-Repo Yield
| Repo | Unique Emails | Notes |
|------|--------------|-------|
| bitcoin/bitcoin | 34 | Highest yield; many noreply/github emails filtered |
| aave/aave-v3-core | 12 | All 12 already in DB (0 new) |
| compound-finance/compound-protocol | 12 | 1 new (vlddm) |
| curvefi/curve-contract | 8 | 1 new (samwerner) |
| ensdomains/ens | 13 | 3 new (nebojsa.urosevic, Makoto, Suhail) |
| smartcontractkit/chainlink | 12 | All 12 already in DB |
| trezor/trezor-firmware | 9 | All 9 already in DB |
| Uniswap/v4-core | 6 | All 6 already in DB |

## Platform Status (Sep 19, 2026)
- Reddit: 403 DEAD (permanent)
- Twitter/X: 401 DEAD (permanent)
- HN Algolia: 0 crypto hits DEAD
- YouTube: Saturated (~250 channels scraped in 2 days by ecosystem)
- GitHub commit mining: ONLY working method

## Notable Quality Findings
13 tier-A leads with real first+last names and valid personal emails: Ignacio Mazzara, Vojtech Vitek, Tolgahan Arikan, Alexander Kolberg, Ahmet Yigiter, Ari Lotter, Peter Kieltyka, Tomasz Dysinski, David Sedlacek, Michael Standen, Shun Kakinoki, Corban Riley, Taylan Pince.

## Bugs Encountered and Fixed
1. **psycopg2 LIKE % escaping**: `LIKE 'crypto%'` in parameterized queries → `LIKE 'crypto%%'`. Caused IndexError on all dedup checks. Without this fix, 0 inserts succeed silently.
2. **Test entries**: `Test Person`, `Test User` etc. from prior QA runs mixed into production DB — flagged for cleanup.