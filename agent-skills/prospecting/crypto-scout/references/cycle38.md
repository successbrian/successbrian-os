# Cycle 38 — Aug 11, 2026 (5-repo sweep, 2 new ecosystem reservoirs)

**29 leads inserted** | DB: 585 → 614 | Zero API calls

## Sources (5 repos, depth 50, direct clone)

| Repo | Raw Authors | Valid Candidates | Inserted | Status |
|------|:-----------:|:----------------:|:--------:|--------|
| `bitcoin/bitcoin` | 322 | 136 | **20** | ~28 remaining at depth 50 |
| `cosmwasm/cosmwasm` | 23 | 9 | **6** | ⭐ NEW RESERVOIR — ~3 remaining |
| `coral-xyz/anchor` | 15 | 6 | **2** | ~2 remaining |
| `cosmos/ibc-go` | 10 | 2 | **1** | ⭐ NEW RESERVOIR — ~1 remaining |
| `babylonlabs-io/babylon` | 7 | 0 | 0 | ~~DEAD END — all corporate/bot~~ |

> **⚠️ CORRECTION (cycle39):** Babylon was declared DEAD END at depth 50. At depth 30, it produced 2 real leads (Mai Quang Hiep, Rafael Tenfen). The pattern: **corporate-backed repos bury individual contributors under corporate maintainers at deep depth. Shallow depth (20-30) surfaces the individuals.** See `references/cycle39.md`.

## Leads

### Bitcoin Core (20 leads)
1. Bram de Boer — bram.deboer@proton.me
2. Calvin Kim — calvin@lightco.in
3. Daniel Kraft — d@domob.eu
4. David A. Harding — dave@dtrt.org
5. Dhruv Mehta — dhruv@bip324.com
6. Elichai Turkel — elichai.turkel@gmail.com
7. Erik Aronesty — erik@q32.com
8. Gregory Maxwell — greg@xiph.org
9. Jeremy Rubin — j@rubin.io
10. Jim Posen — jim.posen@gmail.com
11. Jorge Timon — jtimon@jtimon.cc
12. Karl-Johan Alm — karljohan-alm@garage.co.jp
13. Luke Dashjr — luke@dashjr.org
14. Marco Falke — falke.marco@gmail.com
15. Mark Erhardt — mark@murch.one
16. Pieter Wuille — pieter@wuille.net
17. Russell O'Connor — roconnor@blockstream.com
18. Troy Giorshev — troy.giorshev@gmail.com
19. Vasil Dimov — vd@freemaths.com
20. Yanmaani — yanmaani@cock.li

### Anchor (Solana dev framework) — 2 leads
21. Stepan Fedotov — trixter@osec.io
22. Amal Sudama — amal.sudama@gmail.com

### Cosmos IBC (⭐ NEW) — 1 lead
23. Alex | Cosmos Labs — alex@cosmoslabs.io

### CosmWasm (⭐ NEW) — 6 leads
24. Carlos Mendes — carlosmendessssq@gmail.com
25. Christoph Otter — chris@confio.gmbh
26. Ethan Buchman — ethan@coinculture.ca
27. James Chen — jc@chillurl.com
28. Milan Steiner — milansteiner92@gmail.com
29. Simon Warta — simon@kullo.net

## Reservoir Status (post-cycle38)

| Reservoir | Status | Notes |
|-----------|--------|-------|
| `bitcoin/bitcoin` | ~28 remaining | Depth 50 still producing. Quality remains high (Gregory Maxwell, Pieter Wuille, Luke Dashjr all new this cycle). |
| `cosmwasm/cosmwasm` | ⭐ NEW — ~3 remaining | First mining. 23 raw → 6 leads. CosmWasm smart contract devs. |
| `cosmos/ibc-go` | ⭐ NEW — ~1 remaining | First mining. Small contributor pool. |
| `coral-xyz/anchor` | ~2 remaining | Revisit from cycle35/36. Yield declining. |
| `babylonlabs-io/babylon` | ⚠️ CORRECTED (cycle39) | Depth 50 = 0 leads. Depth 30 = 2 leads. Shallow depth only. |

## Key Discoveries
- **Cosmos ecosystem is a productive new reservoir.** `cosmwasm/cosmwasm` produced 6 leads from a first-ever clone. The broader Cosmos ecosystem (cosmos/cosmos-sdk, cosmos/gaia, osmosis-labs/osmosis, Axelar, Stride, Neutron, Sei) is largely unmined.
- **Bitcoin Core depth 50 still has high-signal contributors.** Despite 7 prior cycles on this repo, heavyweights like Gregory Maxwell (Blockstream co-founder), Pieter Wuille, Luke Dashjr, and Marco Falke were NOT yet in the DB.

## Next Cycle Targets
- `cosmos/cosmos-sdk` — ⭐ HIGH PRIORITY (the main Cosmos SDK repo, 500+ contributors)
- `osmosis-labs/osmosis` — Cosmos DEX, likely high yield
- `bitcoin/bitcoin` depth 100 — try deeper to reach untapped contributors
- `stacks-network/stacks-core` — Bitcoin L2, unmined
- `sei-protocol/sei-chain` — revisit at depth 100 (depth 50 saturated)
