# Cycle 33 (Aug 10, 2026 — IPFS Ecosystem Adjacency, 10-lead cycle, 5 repos)

- **10 leads added** from 5 direct clones (1 auth-gated) + 0 API + 0 YouTube
- **Strategy:** Following cycle32's `ipfs/kubo` discovery (295 contributors), probed the untapped IPFS ecosystem adjacencies: `ipfs/boxo`, `libp2p/go-libp2p`, `multiformats/go-multihash`, and `ipfs/go-ipld-prime`. Combined with TON (remaining reservoir) and Sui.

## Results by Repo

| Repo | Raw | Leads | Status |
|------|-----|-------|--------|
| `ipfs/boxo` | 11 | **3** (Davide Beatrici, Hector Sanjuan, Remi Barbero) | ⭐ NEW RESERVOIR. ~2 remaining. |
| `libp2p/go-libp2p` | 20 | **2** (Dennis Trautwein, Rod Vagg) | ⭐ NEW RESERVOIR. ~3 remaining. |
| `multiformats/go-multihash` | 35 | **2** (Jesse Bouwman ⚡, Jakub Sztandera ⚡) | ⭐ NEW RESERVOIR. Both ProtonMail. ~8 remaining. |
| `ton-blockchain/ton` | 37 | **3** (Andrey Tvorozhkov, Danil Ovchinnikov, Evgeny Kapun) | Continuing reservoir. ~12 remaining. |
| `MystenLabs/sui` | 22 | **0 picks** | Mostly @mystenlabs.com. ~10 remaining. |
| `ipfs/go-ipld-prime` | — | **0** | ❌ AUTH REQUIRED. |

⚡ = ProtonMail user

## Notable

- **ProtonMail signal:** 2/10 picks (20%) — Jesse Bouwman (@protonmail.com) and Jakub Sztandera (@protonmail.ch)
- **42% of git authors filtered as `users.noreply.github.com`** — standard ratio for IPFS-adjacent repos
- **0 API calls** — all direct clones, well under rate limit
- **Time:** ~3 min total (6 parallel clones + filter script + 10 individual inserts)
- **DB:** 527 → 537 crypto-scout records, 562 → 572 emails

## Key Insight

The IPFS ecosystem adjacency strategy paid off exactly as predicted in cycle32. `ipfs/boxo`, `libp2p/go-libp2p`, and `multiformats/go-multihash` were all completely untapped and produced 7 of 10 leads (70%). `go-ipld-prime` is auth-gated — may require a fork or mirror clone.

**Remaining untapped IPFS adjacencies:** `ipfs/go-datastore`, `ipfs/go-ipfs-config`, `ipfs/go-fetcher`, `libp2p/go-libp2p-kad-dht`, `multiformats/go-multiaddr`, `multiformats/go-multicodec`.

## Next Cycle Targets

- `multiformats/go-multihash` (~8 remaining — both ProtonMail, high-signal)
- `ipfs/boxo` (~2 remaining, near-saturated)
- `libp2p/go-libp2p` (~3 remaining)
- `ton-blockchain/ton` depth 100 (~12 remaining)
- Explore: `ipfs/go-datastore`, `libp2p/go-libp2p-kad-dht`, `multiformats/go-multiaddr`
