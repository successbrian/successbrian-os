# Sep 7, 2026 Crypto Scout Cycle — Mid-Size Repo Atom+.patch Technique

## Session Context
- **Legacy pool status:** Fully saturated (Sep 6 cycle: 0% yield, 0 new prospects from 59/60 repos)
- **Fresh-repo API mining:** Blocked by scam repo contamination (`created:>2026-07-01` pool dominated by drainers/fake-balance tools)
- **New technique:** Mid-size repos (10–100 stars) via GitHub Search API + Atom feed + `.patch` extraction

## Execution
1. Searched GitHub for repos by star range (`stars:10..100`) rather than creation date
2. Filtered for public repos via API status check
3. Extracted commit SHAs from Atom feed (`/commits/main.atom` or `/commits/master.atom`)
4. Retrieved author name+email from `.patch` endpoint for each SHA
5. Applied standard quality filters (blocked domains, name validation, org-keyword blocking)
6. Cross-source email dedup + source-specific name collision check
7. Atomic CTE insertion with `ON CONFLICT DO NOTHING`

## Results
- **15 repos discovered** via Search API
- **10 repos processed** (Atom feed extraction — no git clone required)
- **14 raw candidates** extracted
- **13 after intra-set dedup**
- **10 clean inserts** (IDs 288761346–288761355, plus 288761360 after replacing 1 junk)

## Final 10 Prospects
| ID | Name | Email | Repo |
|----|------|-------|------|
| 288761346 | Mikko Ohtamaa | mikko@opensourcehacker.com | miohtama/bitcoin-prices |
| 288761347 | James Prestwich | james@prestwi.ch | summa-tx/coins |
| 288761348 | Shannon Appelcline | shannon.appelcline@gmail.com | BlockchainCommons/Pseudonymity-Guide |
| 288761349 | Marin Sagovac | marin@sagovac.com | Frankenmint/PKGenerator_Checker |
| 288761350 | Corentin Mercier | corentin@mercier.link | pybitcash/bitcash |
| 288761351 | Tomasz Rozmus | tomasz.rozmus@gmail.com | renproject/bridge-v2 |
| 288761352 | Alex Winter | aleksander.winter.89@gmail.com | kesar/ethereum-php |
| 288761354 | Alexeev Sergey | alexeev.sergey.a@gmail.com | monosux/ethereum-block-by-date |
| 288761355 | Matt Solomon | matt@mattsolomon.dev | ethereum-optimism/superchain-ops |
| 288761360 | Joaquim Verges | joaquim.verges@gmail.com | thirdweb-dev/python-sdk |

## Quality Actions
- **Removed:** Cesar Rodriguez (`kesarr@gmail.com`) — email local-part has zero correlation to name (throwaway/pseudonym signal per existing pitfall)
- **Replacement:** Joaquim Verges inserted as clean 10th prospect

## Key Observations
1. **No git clone required** — Atom feed + `.patch` extraction is zero-API, zero-clone, ~15s per repo
2. **Scam repo avoidance** — star-range queries (`stars:10..100`) bypass the scam-contaminated `created:` filter pool
3. **Saturation escape valve** — mid-size repos are largely unmined; legacy 60-repo pool is dead
4. **Yield quality** — all 10 prospects have real names matching email local-parts; no org-keyword surnames
5. **Reddit/Twitter/YouTube** remain blocked or low-yield; GitHub commit harvesting is the only viable source
