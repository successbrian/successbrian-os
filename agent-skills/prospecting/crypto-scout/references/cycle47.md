# Crypto Scout — Cycle 47 (Aug 14, 2026, cron)

**9 net-new leads | DB: 776 → 785 (people) | 804 → 813 (emails) | 7 repos probed**

## Strategy

Re-mined `Superalgos/Superalgos` depth 100 (trading-bot ecosystem) plus first-time probes of safe-contracts, Uniswap v3-core, Fuel/graph/lotus re-checks, and Metaplex (Solana). Email + full-table name dedup confirmed 21 of 30 shortlisted candidates already in DB under crypto-scout or other sources — the Superalgos reservoir is now largely drained.

## 9 inserted leads

| Name | Email | Repo | Tag |
|------|-------|------|-----|
| Onder Dal | onder.dal@gmail.com | Superalgos/Superalgos | crypto,trading_bot |
| Victor Caldas | caldas.victor@gmail.com | Superalgos/Superalgos | crypto,trading_bot |
| Patrick Haemmerle | patrick.haemmerle@gmail.com | Superalgos/Superalgos | crypto,trading_bot |
| Oren Kedem | orenku@gmail.com | Superalgos/Superalgos | crypto,trading_bot |
| Nikita Skovoroda | chalkerx@gmail.com | safe-global/safe-contracts | crypto,defi,developer |
| Aryan Tikarya | akaladarshi@gmail.com | filecoin-project/lotus | crypto,storage,developer |
| Diego Algorta | diego@oboxodo.com | metaplex-foundation/metaplex | crypto,solana,developer |
| Dmitrii Goriunov | goriunovd@gmail.com | metaplex-foundation/metaplex | crypto,solana,developer |
| Umanda Jayobandara | umanda.uj@gmail.com | metaplex-foundation/metaplex | crypto,solana,developer |

DB ids: 236871118–236871126.

## Repos probed

| Repo | Result |
|------|--------|
| `Superalgos/Superalgos` (depth 100) | ~60 raw candidates, only 4 net-new — RESERVOIR LARGELY DRAINED |
| `safe-global/safe-contracts` (depth 100) | 1 net-new (Skovoroda) |
| `Uniswap/v3-core` (depth 100) | 0 net-new (Williams/Zinsmeister/Salem all already in DB) |
| `FuelLabs/fuel-core` (depth 50) | 0 net-new |
| `graphprotocol/graph-node` (depth 50) | 0 net-new |
| `filecoin-project/lotus` (depth 50) | 1 net-new (Tikarya) |
| `metaplex-foundation/metaplex` (depth 100) | 3 net-new (Algorta, Goriunov, Jayobandara) — Solana program ecosystem still yielding |

## Auth-gated Solana program repos (skip next time)

`jup-ag/jupiter-core`, `raydium-io/raydium`, `tensor-hq/tensor`, `bonfida/solana-name-service`, `phantom/sdk` — all return "could not read Username" (private or moved). Only `metaplex-foundation/metaplex` is public.

## Key findings

- **`people.people.id` DEFAULT `nextval` confirmed working** — plain `INSERT ... RETURNING id` succeeds (cycle46 note holds).
- **psql `-t -A -c "INSERT ... RETURNING id"` still prints the command tag `INSERT 0 1`** on stdout alongside the id. When capturing `RETURNING id` in Python subprocess, take `out.split('\n')[0]` — otherwise the id string becomes `"<id>\nINSERT 0 1"` and the follow-up email INSERT breaks with a syntax error. This is a recurring trap for scout scripts.
- **Superalgos reservoir drained.** ~60 raw candidates at depth 100 → only 4 net-new after dedup. Mark it EXHAUSTED for depth ≤100; only a deeper (300+) re-mine would surface older contributors.
- **Metaplex still yields** — 3 net-new Solana devs. Other public Solana program repos to try: `orca-so/whirlpools`, `drift-labs/protocol-v2`, `Marinade-Finance/*`, `mango-markets/*`, `coral-xyz/anchor` (Anchor is the Solana program framework — likely a large fresh reservoir).

## Next cycle targets

- `coral-xyz/anchor` (Solana program framework — large, likely unmined)
- `orca-so/whirlpools`, `drift-labs/protocol-v2`, `Marinade-Finance/marinade-finance`
- `bitcoin/bitcoin` depth 300 re-mine (still ~100 clean personal-email candidates per cycle46)
- `safe-global/safe-contracts` deeper contributor mining
- Ethereum periphery: `aave/aave-v3-periphery`, `Uniswap/v4-core`, `balancer/balancer-v2-monorepo`
