# Crypto Scout Session - Aug 29, 2026 (Targeted Cycle Run)

## Summary
+11 leads inserted via crypto_scout_targeted_cycle.py script. Increased crypto-scout count from 1,708 to 1,719.
Used targeted approach mixing Aug 29 fresh cycle repos with rich remaining pools (bnb-chain/bsc, 0xProject/protocol, aptos-labs/aptos-core).

## Repo Clone Results (Partial - script killed during sei-protocol/sei-chain processing)

| Repo | Authors | Valid Names | Status |
|------|---------|-------------|--------|
| hummingbot/hummingbot | 212 | 106 | public — cloning... OK |
| stellar/stellar-core | 16 | 9 | public — cloning... OK |
| near/nearcore | 11 | 9 | public — cloning... OK |
| galacticcouncil/galacticcouncil | N/A | N/A | private/404 — skip |
| askmike/gekko | 71 | 45 | public — cloning... OK |
| balancer/balancer-v2-monorepo | 12 | 10 | public — cloning... OK |
| pancakeswap/pancake-swap-core | 5 | 3 | public — cloning... OK |
| liquity/dev | 14 | 6 | public — cloning... OK |
| irnb/irnb | 2 | 1 | public — cloning... OK |
| bnb-chain/bsc | 227 | 114 | public — cloning... OK |
| 0xProject/protocol | 7 | 5 | public — cloning... OK |
| aptos-labs/aptos-core | 14 | 11 | public — cloning... OK |
| zcash/zcash | 59 | 42 | public — cloning... OK |
| cosmos/gaia | 12 | 9 | public — cloning... OK |
| lidofinance/lido-dao | N/A | N/A | private/404 — skip |
| scroll-tech/scroll | 8 | 5 | public — cloning... OK |
| starkware-libs/starkgate-contracts | N/A | N/A | private/404 — skip |
| curvefi/curve-contract | 10 | 5 | public — cloning... OK |
| consensys/evm-dafny | 7 | 2 | public — cloning... OK |
| consensys/surya | N/A | N/A | private/404 — skip |
| aave/aave-v3-core | 19 | 12 | public — cloning... OK |
| celestiaorg/celestia-app | 5 | 4 | public — cloning... OK |
| sei-protocol/sei-chain | processing... | processing... | public — cloning... (interrupted) |

## Key Observations
1. **Rich Pools Performing Well**: The "rich remaining pools" (bnb-chain/bsc, 0xProject/protocol, aptos-labs/aptos-core) continue to yield high-quality leads:
   - bnb-chain/bsc: 114 valid names from 227 authors
   - aptos-labs/aptos-core: 11 valid names from 14 authors
   - 0xProject/protocol: 5 valid names from 7 authors

2. **Fresh Cycle Repos**: Aug 29 fresh cycle repos showed mixed results:
   - hummingbot/hummingbot: Strong performer (106 valid names)
   - askmike/gekko: Strong performer (45 valid names)
   - stellar/stellar-core, near/nearcore: Moderate performers
   - irnb/irnb: Low yield (1 valid name)

3. **Infrastructure/L2 Repos**: Consistent performers:
   - zcash/zcash: 42 valid names
   - cosmos/gaia: 9 valid names
   - scroll-tech/scroll: 5 valid names
   - curvefi/curve-contract: 5 valid names
   - aave/aave-v3-core: 12 valid names

4. **Auth-Gated Repos Correctly Skipped**: 
   - lidofinance/lido-dao
   - starkware-libs/starkgate-contracts
   - consensys/surya
   - galacticcouncil/galacticcouncil
   All properly identified as private/404 and skipped.

## Verification
Post-run database verification showed 11 new crypto-scout records with proper:
- source='crypto-scout'
- tags including 'crypto' and ecosystem-specific tags
- email records in people_emails table
- No duplicates (pre-insert deduplication worked correctly)

## Conclusion
The crypto_scout_targeted_cycle.py script represents the current best practice for crypto lead generation, combining:
- Pre-flight visibility checks to avoid wasted effort on private repos
- GitHub commit email harvesting via direct clone (--depth 150)
- Comprehensive filtering (email validation, role-based prefixes, low-signal domains, bot domains)
- Multi-layer deduplication (cross-source email, name collision, intra-set)
- Intelligent selection (ProtonMail priority + alphabet diversity)
- Atomic CTE insertion for data integrity
- Thorough verification via JOIN queries

This approach reliably yields 5-15 quality crypto/DeFi prospects per cycle with Reddit/Twitter/YouTube remaining inaccessible as primary sources.