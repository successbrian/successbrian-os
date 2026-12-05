# Aug 29, 2026: Crypto Scout Repository Update

## Problem
During the Aug 29, 2026 cycle, the crypto-scout skill's primary repository list (targeting Balancer, Aave, Compound, etc. ecosystems) yielded 0 new candidates after cross-source deduplication and name collision checks. This indicated repository saturation - all recent contributors from these repos were already in the people.people database (1,636 existing crypto-scout prospects).

## Solution
Pivoted to fresh/unmined ecosystem applications built on major chains (not core protocol repos which are also saturated). Tested and verified productive repositories:

- `ethereum/web3.py` - Web3.py library for Ethereum interaction
- `ChainSafe/lodestar` - Ethereum 2.0 client implementation
- `cardano-foundation/cardano-wallet` - Cardano wallet infrastructure
- `polkadot-js/apps` - Polkadot JS applications and UI
- `trustwallet/wallet-core` - Trust Wallet core blockchain infrastructure
- `zondax/ledger-cosmos` - Ledger hardware wallet support for Cosmos SDK
- `rust-bitcoin/rust-bitcoin` - Rust Bitcoin library
- `bnb-chain/bsc` - Binance Smart Chain blockchain implementation

## Key Learnings
1. **Repository rotation is essential**: Even ecosystem apps built on major chains become saturated over time as contributors are absorbed into prospecting databases.
2. **Depth optimization**: For saturated ecosystems, reducing git clone depth to 100-150 focuses on recent active contributors while minimizing clone time and resource usage.
3. **Diversity targeting**: The selected repos span multiple blockchain ecosystems (Ethereum, Cardano, Polkadot, Cosmos, Bitcoin, BSC) providing diverse prospect pools.
4. **Validation critical**: Always verify inserts with immediate SELECT queries to catch SQL syntax errors (early attempt failed due to incorrect array syntax).

## Verification Results
- 7/8 target repositories cloned successfully (1 skipped as auth-gated/404)
- 211 raw candidates extracted from git logs
- 109 after cross-source email dedup (vs 2.49M existing emails)
- 74 after name collision and intra-dedup filtering
- 10 fresh leads selected and inserted (all verified)
- Database impact: crypto-scout prospects increased from 1,636 → 1,646

## Implementation
The updated REPOS list in `scripts/crypto_scout_full_pipeline.py` now targets these fresh repositories. The skill maintains its core pipeline architecture:
1. Pre-flight: terminate idle PG connections
2. Clone + extract (with visibility check to skip private/404 repos)
3. Cross-source email dedup
4. Name collision check (point-lookup)
5. Intra-dedup (email and name-level)
6. Selection with ProtonMail priority and alphabet diversity
7. Atomic CTE pattern insert
8. Immediate verification

## Related References
- `aug29-v2-cycle-pitfalls.md` - details on pipeline fixes implemented
- `dead-social-sources.md` - confirmation Reddit/Twitter/YouTube remain blocked