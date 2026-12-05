# Crypto Scout Fresh-Category Session — Sep 18, 2026

## Context
Primary crypto repos (chainlink, aave, uniswap, etc.) and adjacent repos (ENS, OpenZeppelin, Curve, Compound) all 95%+ DB-saturated. Tested 10 repos in NEW ecosystem categories.

## Platform Status
- Reddit: 403 DEAD
- Twitter: 401 DEAD
- YouTube: saturated
- HN Algolia: empty for crypto terms
- **GitHub clone: ONLY viable method**

## Repos Cloned (10)
| Repo | Category | Raw Contacts | Net-New | Status |
|------|----------|-------------|---------|--------|
| flashbots/mev-inspect-py | MEV/Analytics | 139 | 5 | OPEN |
| team-exor/eiquidus | Block explorer | 63 | 1 | OPEN |
| getfloresta/Floresta | Bitcoin client | 216 | 1 | Saturated |
| 0xcregis/anychain | Multi-chain wallet | 50 | 0 | Saturated |
| MutinyWallet/mutiny-node | Wallet SDK | 114 | 0 | Saturated |
| nirholas/cryptocurrency.cv | Crypto data API | 59 | 0 | Saturated |
| snapshot-labs/snapshot | DAO governance | 50 | 0 | Saturated |
| goipay/goipay | Payment processor | 99 | 0 | Saturated |
| iloveitaly/crypto-index-fund-bot | Index fund | 50 | 0 | Saturated |
| ScopeLift/flexible-voting | DAO governance | 50 | 0 | Saturated |

Total: 472 raw leads to 7 candidates to 1 duplicate to 1 marginal to 6 inserts to 5 quality. Removed Chris G./hey@imchris.me no name-email correlation suspicious email prefix.

## Key Findings

### Cross-Ecosystem Saturation is Real
9 of 10 fresh repos produced near-zero net-new. Their contributors were already captured via core DeFi repos (chainlink, aave, uniswap, flashbots) in prior cycles. flashbots/mev-inspect-py was the exception — MEV/analytics is genuinely under-mined compared to core DeFi infrastructure.

### Highest-Yield Sources
- flashbots/mev-inspect-py: 5/139 = 3.6% conversion. All 5 quality (name-email correlation, Gmail domains). Names: Joe Uhren, Max Holloway, Gui Heise, Ryan Radomski, Igor Igamberdiev.
- team-exor/eiquidus: 1/63 = 1.6% conversion. Joe Uhren also appeared here.

## Insert Pattern
Email-first psycopg2 dedup: SELECT person_id FROM people.emails WHERE lower(email) = %s, if not found INSERT person then INSERT email in same transaction. Simpler than DO-block, avoids name-collision risk.

## Primary Email Fix
All 6 initial inserts had primary_email=NULL — forgot to include in INSERT. Updated via: UPDATE people.people SET primary_email = e.email FROM people.emails e WHERE people.id = e.person_id AND people.id IN (...).

## GitHub API Rate Limit
30/60 remaining after session. Used direct clones (zero API calls) for all 10 repos.

## Next Cycle Recommendation
1. Mega-repo full-contributor sweep on flashbots/mev-inspect-py at depth 200
2. Target crypto payment repos (circle, stripe-crypto) and wallet infra (correct repo paths needed)
3. Pre-check email overlap before cloning — collect candidate emails first, ONE query against people.emails tells you if cloning is worth it
