# Crypto Scout — Cycle45 (Aug 13, 2026)

**Result: 10 net-new leads. DB: 766 → 776 (people).**

## Strategy: cycle44 "next cycle" targets + 3 brand-new reservoirs

Mined 8 repos (all direct clones, zero API calls). Three were never mined in 44 prior cycles:

| Repo | Depth | Result |
|------|-------|--------|
| `btcsuite/btcd` | 50 | ✅ 4 leads (32 raw candidates — LARGE fresh reservoir, ~25 remaining) |
| `bitcoinjs/bitcoinjs-lib` | 50 | ✅ 2 leads (15 candidates — ~12 remaining) |
| `ethereum/remix-project` | 50 | ✅ 1 lead (9 candidates — ~8 remaining) |
| `ethereum/solidity` | 200 | ✅ 1 lead (19 candidates, ~8 remaining at depth 200) |
| `rust-bitcoin/rust-bitcoin` | 200 | ✅ 2 leads (101 candidates at depth 200 — deep reservoir) |
| `bitcoin/bitcoin` | 300 | ✅ 1 lead (702 raw, ~340 candidates remain) |
| `openzeppelin/openzeppelin-contracts` | 300 | 0 picked (18 candidates, most corporate @openzeppelin.com) |
| `ethereumjs/ethereumjs-monorepo` | 50 | ❌ 0 candidates (all corporate/bot emails) |

## 10 inserted leads

| ID | Name | Email | Repo |
|----|------|-------|------|
| 236663580 | Tavian Dev | tavian.dev@proton.me | ethereum/solidity |
| 236663595 | Jakub Gladysz | jakub.gladysz@protonmail.com | rust-bitcoin/rust-bitcoin |
| 236663604 | Shing Him Ng | shinghim@protonmail.com | rust-bitcoin/rust-bitcoin |
| 236663609 | William Bright | wbright@protonmail.com | bitcoin/bitcoin |
| 236663614 | Jonathan Harvey-Buschel | j.s.harbus@gmail.com | btcsuite/btcd |
| 236663615 | Lars Lehtonen | lars.lehtonen@gmail.com | btcsuite/btcd |
| 236663616 | Sam Eiderman | sameid@gmail.com | btcsuite/btcd |
| 236663617 | Syed Jafri | syedjafri97@gmail.com | bitcoinjs/bitcoinjs-lib |
| 236663618 | Joseph Izang | josephizang@gmail.com | ethereum/remix-project |
| 236663619 | Santiago Rincon | santiagorincon2001@gmail.com | btcsuite/btcd |

## Key discoveries

1. **`btcsuite/btcd` is the biggest fresh Go repo reservoir.** 32 raw personal-email candidates at depth 50 — never touched in 44 cycles. It's the Go Bitcoin full-node implementation (LN ecosystem). ~25 candidates remain. TOP PRIORITY next cycle.

2. **Name-level dedup is now mandatory** — the email-only dedup (used in cycle44) misses same-person-different-email cases. `Alexey Gradoboev` (gmail in DB) re-appeared with a protonmail email; `Hernan Marino` and `Thomas Giudici` were already in DB under different emails. Query `people.people` by (first_name,last_name,source) before inserting, not just email.

3. **4 ProtonMail leads** (Tavian Dev, Jakub Gladysz, Shing Him Ng, William Bright) — crypto-native signal continues to hold.

4. **`id` column default confirmed working** (cycle44 note) — plain `INSERT ... (first_name,last_name,source,tags,status)` without explicit id works. Sequence is shared with concurrent agents (ids jumped 236663580→595→604 between my inserts), so always re-query id by name+source rather than assuming increment.

## Next cycle repos

- `btcsuite/btcd` depth 100+ (~25 remaining, largest fresh reservoir) — TOP PRIORITY
- `bitcoinjs/bitcoinjs-lib` depth 100 (~12 remaining)
- `ethereum/remix-project` depth 100 (~8 remaining)
- `ethereum/solidity` depth 200 (~8 remaining)
- `rust-bitcoin/rust-bitcoin` depth 200 (still ~95 candidates — mine more)
- `bitcoin/bitcoin` depth 300 (still ~340 candidates)
- New adjacencies to probe: `lightninglabs/loop`, `lightninglabs/pool`, `btcsuite/btcwallet`, `decred/dcrd` (btcd fork), `bitcoinjs/*` sub-repos, `ethereum/remix-plugins-directory`, `vyperlang/vyper` sub-repos
