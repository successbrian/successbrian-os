# Cycle 37 — Aug 11, 2026 (4-repo sweep, 3 of 4 saturated)

**10 leads inserted** | DB: 575 → 585 | Zero API calls

## Sources (4 repos, depth 50, direct clone)

| Repo | Raw Authors | Valid Candidates | Inserted | Status |
|------|:-----------:|:----------------:|:--------:|--------|
| `bitcoin/bitcoin` | 333 | 55 | **7** | ~48 remaining |
| `jito-foundation/jito-solana` | 22 | 5 | **3** | ⚠️ SATURATED at depth 50 |
| `makerdao/dss` | 14 | 0 | 0 | FULLY SATURATED |
| `wormhole-foundation/wormhole` | 12 | 1 | 0 | 1 single-name, skipped |

## Leads

### Jito (Solana MEV infrastructure)
1. Alex Pyattaev — alex.pyattaev@anza.xyz
2. Rory Harris — rory.harris@anza.xyz
3. Yihau Chen — yihau.chen@icloud.com

### Bitcoin Core
4. Andrew Chow (achow101) — achow101-github@achow101.com — Bitcoin Core maintainer
5. Antoine Poinsot — mail@antoinep.com
6. Carl Dong — contact@carldong.me
7. James O'Beirne — james.obeirne@gmail.com
8. Jameson Lopp — jameson.lopp@gmail.com — Casa CTO, prominent bitcoiner
9. Jeremy Rand — jeremyrand@airmail.cc
10. Jesse Barton — jessebarton95@gmail.com

## Reservoir Status (post-cycle37)

| Reservoir | Status | Notes |
|-----------|--------|-------|
| `bitcoin/bitcoin` | ~48 remaining | Depth 50 yield declining. Picking up long-tail contributors now. |
| `jito-foundation/jito-solana` | SATURATED | All valid contributors at depth 50 mined (7 total: 4 cycle36 + 3 cycle37) |
| `makerdao/dss` | SATURATED | All 14 contributors in DB |
| `wormhole-foundation/wormhole` | SATURATED | Only 1 single-name remaining (Adam, skipped) |

## Next Cycle Targets

- `bitcoin/bitcoin` depth 50: can squeeze 5-7 more, but declining quality
- Need NEW unmined reservoirs:
  - Cosmos IBC tooling: `cosmos/ibc-go`, `cosmwasm/cosmwasm`
  - Bitcoin L2s: `babylonlabs/babylon`, `stacks-network/stacks-core`
  - Solana apps not yet auth-walled (Jupiter, Raydium, Tensor, Magic Eden are now gated)

## Auth-Walled Repos (confirmed this cycle)
- `makerdao/dss` — all 14 contributors already in DB
- `jito-foundation/jito-solana` — depth 50 exhausted
- Solana ecosystem: Jupiter, Raydium, Tensor, Bonfida, Magic Eden, Phantom — all auth-gated
