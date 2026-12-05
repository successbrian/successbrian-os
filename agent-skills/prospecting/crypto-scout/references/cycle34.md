# Cycle 34 (Aug 11, 2026 — IPFS Adjacency Exhaustion + Arweave Discovery, 10-lead cycle, 10 repos)

- **10 leads added** from 10 direct clones + 0 API + 0 YouTube
- **Strategy:** Exhausted remaining IPFS adjacencies (go-datastore, go-libp2p-kad-dht, go-multicodec), revisited TON at depth 100, and probed completely new reservoirs (Arweave, ipfs-config, filecoin, fuel, livepeer, graph).

## Results by Repo

| Repo | Raw | Leads | Status |
|------|-----|-------|--------|
| `ton-blockchain/ton` (depth 100) | 37 | **4** (Dan Klishch, Malte Kiesel, Vadim Averin, Marat S ⚡) | Continuing. ~8 remaining. |
| `ArweaveTeam/arweave` | 5 | **2** (James Piechota, Lev Berman ⚡) | ⭐ NEW RESERVOIR. ~3 remaining. |
| `multiformats/go-multihash` | 17 | **1** (Md Mushfiqur Rahim) | ⚠️ NEAR-SATURATED. ~7 remaining (mostly ProtonMail). |
| `multiformats/go-multiaddr` | 16 | **1** (Srdjan Stankovic — name recovered) | ⚠️ NEAR-SATURATED. ~2 remaining. |
| `ipfs/go-ipfs-config` | 12 | **1** (Petar Maymounkov) | ⭐ NEW RESERVOIR. ~3 remaining. |
| `graphprotocol/graph-node` | 6 | **1** (Petko Pavlovski ⚡) | ⚠️ NEAR-SATURATED. ~3 remaining. |
| `ipfs/go-datastore` | 11 | **0** | ⚠️ SATURATED. All in DB. |
| `libp2p/go-libp2p-kad-dht` | 5 | **0** | ⚠️ SATURATED. All in DB. |
| `multiformats/go-multicodec` | 11 | **0** | ⚠️ SATURATED. All in DB. |
| `filecoin-project/lotus` | 6 | **0** | ⚠️ SATURATED. All in DB. |
| `FuelLabs/fuel-core` | 5 | **0** | ⚠️ SATURATED. All in DB. |
| `livepeer/go-livepeer` | 5 | **0** | ⚠️ SATURATED. All in DB. |

⚡ = ProtonMail user

## Notable

- **ProtonMail signal:** 3/10 picks (30%) — Marat S, Lev Berman, Petko Pavlovski
- **Single-char last name accepted:** Marat S (ProtonMail user with `dungeon666master@protonmail.com`) — the ProtonMail signal justified accepting a single-initial last name. New rule: ProtonMail users can have single-char last names.
- **Name recovery:** Srdjan Stankovic recovered from email `stankovic.srdjo@gmail.com` — git name was "Srdjan S" (single-char last). Handle "Petko Pavlovski" was in KNOWN_NAMES but NOT actually in DB — false positive dedup fixed.
- **10 repos → 10 leads:** 1:1 ratio — worst yet. The saturation wall is definitive.
- **0 API calls** — all direct clones
- **Time:** ~3 min total
- **DB:** 537 → 547 crypto-scout records, 572 → 582 emails

## Key Insight

At 547 DB records, the repo-to-lead ratio has collapsed to 1:1. The IPFS ecosystem adjacency strategy is now fully mined — all IPFS-adjacent repos are either saturated or near-saturated. Arweave is a small but fresh reservoir. TON depth-100 continues to produce but yield is declining (4 this cycle vs 3 in cycle33). The only viable path forward is targeting completely new ecosystems that have never been touched: Polkadot parachains, Solana program repos, Aptos Move modules, or cross-chain interoperability protocols (Polymer, IBC solo machine, etc.).

## Next Cycle Targets

- `ton-blockchain/ton` depth 200 (~8 remaining)
- `ArweaveTeam/arweave` (~3 remaining)
- Explore: `polymerdao/polymer`, Solana ecosystem program repos, Aptos Move modules, Polkadot parachains
