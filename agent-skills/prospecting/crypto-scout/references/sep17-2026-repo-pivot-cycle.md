# Sep 17 2026 — Crypto Scout Adjacent-Ecosystem Pivot Cycle

## Context
After 5+ rounds of mining primary crypto repos (chainlink, aave, uniswap, lightningnetwork/lnd), email dedup against DB exceeded 95% (46/47 emails already in DB). These specific repos were mined — but the Web3 ecosystem was NOT exhausted.

## Pivot Strategy
When primary repos return >95% dedup, switch to ADJACENT-ECOSYSTEM repos that haven't been cloned:
- ensdomains/ens — ENS core devs (4 leads, all new)
- ipfs/go-ipfs — IPFS/P2P devs (28 leads, ~15 new)
- compound-finance/compound-protocol — DeFi lending (8 leads, ~6 new)
- curvefi/curve-contract — DeFi stablecoin (4 leads, ~3 new)
- ethereumbook/ethereumbook — Ethereum education (15 leads, ~10 new)

## Results
- 76 leads from 4 fresh repos (vs 1 new from 4 saturated repos)
- 10 inserted into DB (IDs 290643020-290643028, + existing Nick Johnson email)
- Notable: Nick Johnson (ENS lead architect, arachnid@notdot.net)

## Saturation Detection
- WRONG: extra_data LIKE '%repo%' — unreliable, returns 0
- RIGHT: SELECT lower(email) FROM people.emails WHERE lower(email) IN ('em@list') — indexed, instant

## Key Insight
Primary repos share contributor pools (70%+ overlap). Adjacent-ecosystem repos = different contributor pools. ENS devs ≠ Uniswap devs ≠ IPFS devs.
