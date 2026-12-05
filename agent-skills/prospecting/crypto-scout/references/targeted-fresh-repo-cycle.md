# Targeted Fresh Repo Cycle Script

## `scripts/crypto_scout_targeted_cycle.py`

Refined implementation of the proven GitHub commit harvesting approach from the crypto-scout skill. Used in the Aug 29 cron run to insert 10 new crypto prospects.

### What it does
- Targets 26 proven fresh repositories (mix of Aug 29 fresh cycle repos + rich remaining pools)
- Checks repo visibility via curl HEAD before cloning (skips private/404)
- Clones with `git clone --depth 150` to surface full contributor ecosystem
- Extracts author names/emails from commit history
- Filters with strict validation (fixes Aug 28 `.lan`/`.local` bug, role-based prefixes, low-signal domains, bot domains)
- Cross-source email deduplication against ALL `people.emails` (2.5M+ emails)
- Point-lookup name collision check against ALL sources (not just crypto-scout)
- Intra-set name deduplication (same person, multiple emails)
- Selects up to 10 leads: ProtonMail priority (3) + alphabet diversity (7)
- CTE atomic insert pattern (person + email in single transaction)
- Verification via JOIN query

### Proven repo list (22 cloned in Aug 29 run)
**Aug 29 fresh cycle repos:** hummingbot/hummingbot, stellar/stellar-core, near/nearcore, askmike/gekko, balancer/balancer-v2-monorepo, pancakeswap/pancake-swap-core, liquity/dev, irnb/irnb
**Rich remaining pools:** bnb-chain/bsc, 0xProject/protocol, aptos-labs/aptos-core
**Additional proven:** zcash/zcash, cosmos/gaia, scroll-tech/scroll, curvefi/curve-contract, consensys/evm-dafny, aave/aave-v3-core, celestiaorg/celestia-app, sei-protocol/sei-chain, strangelove-ventures/horcrux, cosmwasm/cosmwasm, neutron-org/neutron
**Skipped (private/404):** galacticcouncil/galacticcouncil, lidofinance/lido-dao, starkware-libs/starkgate-contracts, consensys/surya

### Results (Aug 29 run)
- 22 repos cloned
- 449 valid candidates extracted
- 220 cross-source email duplicates removed
- 105 name collisions filtered
- 7 intra-set name duplicates collapsed
- 137 clean candidates remaining
- 10 leads selected and inserted
- DB total crypto-scout: 1,680 → 1,690

### Usage
```bash
python3 scripts/crypto_scout_targeted_cycle.py
```

### Key fixes incorporated
1. **Email validation** — strict regex `^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$` + TLD blocklist (.local, .lan, .internal, .test, .example, .localhost) + role-based prefix filter (admin@, info@, support@, etc.) + low-signal domain filter (@88.com, @foxmail.com, @qq.com, etc.)
2. **Cross-source dedup** — mandatory per Aug 26 learning (check against ALL people.emails, not just crypto-scout)
3. **Point-lookup name collision** — avoids table-scan timeout under load
4. **NFKD normalization** — handles accented names (Łukasz → Lukasz, etc.)
5. **ProtonMail signal** — prioritized as high-value crypto-native indicator
6. **Alphabet diversity** — spreads picks across last-name buckets for portfolio diversity