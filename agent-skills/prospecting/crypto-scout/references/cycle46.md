# Crypto Scout — Cycle 46 (Aug 13, 2026, cron)

**11 net-new leads | DB: 741 → 752 (people) | 8 repos probed**

## Strategy

Re-mined `bitcoin/bitcoin` depth 300 (still ~400 email-deduped candidates) plus first-time probes of Ethereum/DeFi, Web3 identity, and trading-bot adjacency repos. Cross-source name dedup (full `people.people`, not just `source='crypto-scout'`) caught 4 famous contributors already present under other sources.

## 11 inserted leads

| Name | Email | Repo |
|------|-------|------|
| Andrew Poelstra | apoelstra@wpsoftware.net | bitcoin/bitcoin |
| Riccardo Spagni | ric@spagni.net | bitcoin/bitcoin |
| Mark Friedenbach | mark@friedenbach.org | bitcoin/bitcoin |
| Paul Razvan Berg | prberg@proton.me | safe-global/safe-contracts |
| Franco Victorio | victorio.franco@gmail.com | safe-global/safe-contracts |
| Felix Leupold | felixleupold90@gmail.com | gnosis/gp-v2-contracts |
| Rustem Kurmaev | rustboyar@gmail.com | aave/aave-v3-origin |
| Victor Naumik | vicnaum@gmail.com | lens-protocol/core |
| Grzegorz Swirski | sognat@gmail.com | worldcoin/world-id-contracts |
| Ara Adkins | me@ara.io | worldcoin/world-id-contracts |
| Shane Vitarana | shanev@gmail.com | CosmWasm/cw-plus |

## Skipped (already in DB under other sources)

Casey Rodarmor, James Hilliard, Miguel Piedrafita, Kyle Gabriel.

## Repos probed

| Repo | Result |
|------|--------|
| `bitcoin/bitcoin` (depth 300) | 1,490 authors → 418 email-deduped candidates (many corporate/.edu/junk to filter) |
| `safe-global/safe-contracts` (depth 100) | 2 leads (Berg, Victorio) |
| `gnosis/gp-v2-contracts` (depth 100) | 1 lead (Leupold) |
| `lens-protocol/core` (depth 100) | 1 lead (Naumik) |
| `worldcoin/world-id-contracts` (depth 100) | 2 leads (Swirski, Adkins) |
| `aave/aave-v3-origin` (depth 100) | 1 lead (Kurmaev) |
| `CosmWasm/cw-plus` (depth 100) | 1 lead (Vitarana) |
| `Superalgos/Superalgos` (depth 100) | 1.8G, 308 authors — large reservoir, Kyle Gabriel already in DB; many more candidates remain |
| `polygon/polygon-edge` | ❌ AUTH-GATED |
| `zora-co/api-contracts` | ❌ AUTH-GATED |

## Key findings

- **`people.people.id` now has a DEFAULT `nextval('people.people_id_seq')`.** The June 27 sequence pitfall is RESOLVED — plain INSERT without explicit `id` works. Verified against information_schema.
- **Cross-source name dedup is the new frontier.** 4 of 15 planned leads (Casey Rodarmor, James Hilliard, Miguel Piedrafita, Kyle Gabriel) were already in `people.people` under OTHER sources — email dedup missed them because their git email differs from the stored email. Always name-check against the full table, not just `source='crypto-scout'`.
- **`Superalgos/Superalgos` is a fresh large reservoir** (308 authors, trading-bot ecosystem) — only 1 of my picks was new; dozens more clean personal-email candidates remain.
- **`aave/aave-v3-origin` ≠ `aave/aave-v3-core`** — distinct repo, yielded Rustem Kurmaev (gmail).
- **safe-global/safe-contracts** yielded 2 high-value Solidity devs (Paul Razvan Berg = PRBMath author, Franco Victorio = Safe/Hardhat core).

## Next cycle targets

- `Superalgos/Superalgos` depth 100 (~dozens remaining — trading-bot ecosystem)
- `bitcoin/bitcoin` depth 300 (still ~100+ clean personal-email candidates after corporate/.edu/junk filtering)
- `safe-global/safe-contracts` (more contributors beyond top-N)
- Re-test Solana program repos (jup-ag/jupiter-core, raydium-io, tensor-hq, bonfida, magiceden-oss, phantom/sdk)
- `Uniswap/v3-core` (~3 remaining per cycle45)
- `FuelLabs/fuel-core`, `graphprotocol/graph-node`, `filecoin-project/lotus` (~1-2 remaining each)
