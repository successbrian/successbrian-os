# Crypto Scout — Historical Cycle Log

Full cycle-by-cycle history. Kept as reference for saturation tracking and reservoir depletion analysis.

## Cycle 32 (Aug 10, 2026 — 6 new L1/infra ecosystems, 24-lead cycle, 11 repos)

- **24 leads added** from 11 direct clones + 0 API + 0 YouTube
- **Wave 1 — Fresh ecosystem sweep (9 leads, 8 repos):**
  - `ton-blockchain/ton`: **3 leads** (33%) — Kirill Emelyanenko, Oleg Vallas, Anatoly Korniltsev. ⭐ NEW RESERVOIR! TON blockchain, ★3K+. 21 raw at depth 50. ~15 remaining.
  - `FuelLabs/fuel-core`: **2 leads** (22%) — James Mitchell Turner, Saeid Dadkhah. ⭐ NEW RESERVOIR! Fuel modular execution layer, ★50K+. 10 raw at depth 50. ~6 remaining.
  - `MystenLabs/sui`: **1 lead** (11%) — Damir Ruslanovich. ⭐ NEW RESERVOIR! Sui L1 (Move), ★6K+. 14 raw at depth 50. ~10 remaining.
  - `filecoin-project/lotus`: **1 lead** (11%) — Orjan Roren. ⭐ NEW RESERVOIR! Filecoin node, ★3K+. 11 raw at depth 50. ~7 remaining.
  - `graphprotocol/graph-node`: **1 lead** (11%) — Maksim Dimitrov. ⭐ NEW RESERVOIR! The Graph indexer, ★1K+. 8 raw at depth 50. ~4 remaining.
  - `ArweaveTeam/arweave`: **1 lead** (11%) — Kristof Hetzl. ⭐ NEW RESERVOIR! Arweave storage, ★2K+. 7 raw at depth 50. ~3 remaining.
  - `0xPolygon/polygon-edge`: **0 leads** — 8 raw, all corporate @polygon.technology. SKIP.
  - `lens-protocol/lens-protocol`: **0 leads** — 6 raw, all handles/pseudonyms. SKIP.
- **Wave 2 — Deep clone push (15 leads, 3 repos):**
  - `ipfs/kubo`: **15 leads (capped)** — 🔥 MAJOR DISCOVERY! IPFS implementation, 295 contributors at depth 100. Marten Seemann, Adin Schmahmann, Marcin Rataj, Lucas Molas, Piotr Galar, Sergey Gorbunov, Kapil Sareen, Laurent Senta, Michael Vorburger, Marco Munizaga, Prithvi Shahi, +4 more. Single largest new reservoir since bitcoin/bitcoin. ~100 candidates remain. Corporate domains (Protocol Labs, Cloudflare, Netflix, ConsenSys) correctly blocked.
  - `livepeer/go-livepeer`: **3 leads** — Josh Allmann, Rick Staa, Chris Hobcroft. ⭐ NEW RESERVOIR! Livepeer video infra. ~8 remaining.
  - `paritytech/polkadot-sdk` (depth 100): **0 new leads** — Pages 3+ all @parity.io corporate. DEPTH-100 CONFIRMED SATURATED.
- **Name reversal fix:** Slavic names in "LastName FirstName" format (Emelyanenko Kirill → Kirill Emelyanenko, Dimitrov Maksim → Maksim Dimitrov) detected and reversed.
- **Corporate domain blocklist expanded:** Added netflix.com, cloudflare.com, consensys.net, canonical.com — critical for IPFS ecosystem where major employers dominate contributor lists.
- **DB Insert:** Python subprocess per-lead pattern. 24/24 successful.
- API calls: 0/60 — all direct clones
- Time: ~8 min total (11 clones + 2 waves of filtering + 24 individual inserts)
- DB: 503 → 527 crypto-scout records, 538 → 562 emails
- **Key insight:** `ipfs/kubo` is the single largest unmined reservoir discovered since bitcoin/bitcoin. 295 contributors at depth 100 with strong personal-email yield (many gmail/outlook/protonmail). The IPFS ecosystem (boxo, go-libp2p, go-ipld-prime, multiformats) is completely untapped and represents 4-6 cycles of adjacency mining. TON and Sui are the first L1s mined since Aptos (cycle19) — both produced solid yields at depth 50 and warrant depth-100 revisits. The six ecosystems discovered this cycle (TON, Sui, Fuel, Filecoin/ipfs, Livepeer, Arweave) are all brand-new reservoirs with zero prior extraction. At 527 DB records, the unmined-ecosystem adjacency strategy remains the ONLY viable path and continues to produce 20+ leads per cycle.
- **Next cycle repos:** `ipfs/kubo` depth 200 (~100 remaining — TOP PRIORITY), `ton-blockchain/ton` depth 100 (~15 remaining), `MystenLabs/sui` depth 100 (~10 remaining), `FuelLabs/fuel-core` depth 100 (~6 remaining). Explore: `ipfs/boxo`, `ipfs/go-libp2p`, `ipfs/go-ipld-prime`, `multiformats/*`, `libp2p/*` repos. Livepeer sub-repos.

## Cycle 31 (Aug 10, 2026 — Polkadot SDK + NEAR Protocol, 16-lead cycle, 6 repos)

- **16 leads added** from 6 direct clones + 0 API + 0 YouTube
- `paritytech/polkadot-sdk`: **8 leads** (50%) — ⭐ NEW RESERVOIR! ★2,793. 2 pages at depth 50. Pages 1-2 mined.
- `near/nearcore`: **5 leads** (31%) — ⭐ NEW RESERVOIR! ★2,610. Pages 1-2 mined.
- `near/near-jsonrpc-client-rs`: **2 leads** (13%) — ★52.
- `galacticcouncil/hydration-node`: **1 lead** (6%) — ★207.
- `near/near-sdk-rs`: **0 leads** — all @near.org corporate.
- `paritytech/substrate`: **0 leads** — all @parity.io corporate.
- **Key insight:** Polkadot SDK and NEAR Protocol were both completely untouched ecosystems. 100% of leads were new — zero DB overlap. Both ecosystems are now partially mined (pages 1-2 of each major repo).
- DB: 487 → 503 crypto-scout records

## Cycle 30 (Aug 10, 2026 — CosmWasm + Neutron, 10-lead cycle, 6 repos)

- **10 leads added** from 6 direct clones + 0 API + 0 YouTube
- `neutron-org/neutron`: **6 leads** (60%) — Andrei Zavgorodnii, Julian Compagni, Mikhail Mozhaev, David Uhlmann, Dmitry Klpv, Oleksii Garmash, Dmitriy Mozir. ⭐ NEW RESERVOIR! Cosmos L1. 50 raw at depth 50. ~10 remaining.
- `cosmwasm/cosmwasm`: **2 leads** (20%) — Aaron Ajose, Princeton Mixtey. ⭐ NEW RESERVOIR! CosmWasm smart contracts. ~8 remaining.
- `strangelove-ventures/horcrux`: **1 lead** (10%) — Alex Cheng. NOW SATURATED.
- `cosmos/ibc-apps`: **0 leads** — CONFIRMED SATURATED.
- `cosmos/interchain-security`: **0 leads** — all @cosmoslabs.io corporate.
- `skip-mev/slinky`: **0 leads** — all @skip.money corporate.
- Handle-to-name recovery: 3 leads from camelCase git handles.
- DB: 477 → 487 crypto-scout records

## Cycle 33 (Aug 10, 2026 — IPFS Ecosystem Adjacency, 10-lead cycle, 5 repos)

- **10 leads added** from 5 direct clones (1 auth-gated) + 0 API + 0 YouTube
- **Strategy:** Following cycle32's `ipfs/kubo` discovery, probed IPFS ecosystem adjacencies: `ipfs/boxo`, `libp2p/go-libp2p`, `multiformats/go-multihash`, and `ipfs/go-ipld-prime`.
- `ipfs/boxo`: **3 leads** — Davide Beatrici, Hector Sanjuan, Remi Barbero. ⭐ NEW! 11 raw, ~2 remaining.
- `libp2p/go-libp2p`: **2 leads** — Dennis Trautwein, Rod Vagg. ⭐ NEW! 20 raw, ~3 remaining.
- `multiformats/go-multihash`: **2 leads** — Jesse Bouwman ⚡ProtonMail, Jakub Sztandera ⚡ProtonMail. ⭐ NEW! 35 raw, ~8 remaining.
- `ton-blockchain/ton`: **3 leads** — Andrey Tvorozhkov, Danil Ovchinnikov, Evgeny Kapun. Continuing reservoir, ~12 remaining.
- `MystenLabs/sui`: **0 picks** — all @mystenlabs.com corporate. ~10 remaining.
- `ipfs/go-ipld-prime`: **0 leads** — ❌ AUTH REQUIRED.
- **ProtonMail signal:** 2/10 picks (20%) from multiformats/go-multihash.
- **DB Insert:** Python subprocess per-lead pattern. 10/10 successful.
- API calls: 0/60 — all direct clones. Time: ~3 min.
- DB: 527 → 537 crypto-scout records, 562 → 572 emails
- **Key insight:** IPFS ecosystem adjacency confirmed — 3 untapped repos produced 7 of 10 leads. Remaining IPFS adjacencies: `ipfs/go-datastore`, `ipfs/go-ipfs-config`, `libp2p/go-libp2p-kad-dht`, `multiformats/go-multiaddr`, `multiformats/go-multicodec`.
- **Next cycle repos:** `multiformats/go-multihash` (~8 remaining), `ipfs/boxo` (~2), `libp2p/go-libp2p` (~3), `ton-blockchain/ton` depth 100 (~12). Explore IPFS adjacencies.

## Earlier cycles (27-29 summary)

See the Proven Repo Query Banks section in SKILL.md for per-repo saturation status from cycles 1-31. Key reservoirs discovered: Cosmos ecosystem (Juno, Osmosis, Gaia, IBC tooling), Starknet sub-repos (Madara), Ethereum tooling (Foundry), cross-chain bridges (Axelar, Wormhole, Connext, Hop, Across), DeFi protocols (Aave, Compound, MakerDAO, Pendle, Frax, Morpho, Exactly, Balancer), L1s (Aptos, Avalanche, Solana, NEAR, Polkadot), and Bitcoin Core (100+ leads over 22+ cycles before saturation).
