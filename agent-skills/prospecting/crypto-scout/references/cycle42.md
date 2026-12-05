# Cycle 42 (Aug 13, 2026) — Uniswap v3 discovery + bitcoin depth 300

**Result: 10 leads inserted. DB: 703 → 713.**

## Repos cloned (depth noted)
| Repo | Depth | Result |
|------|-------|--------|
| `bitcoin/bitcoin` | 300 | ⭐ 7 leads — fresh layer below depth-100 window |
| `Uniswap/v3-periphery` | 100 | ⭐ NEW RESERVOIR — 2 leads (Moody Salem, Noah Zinsmeister) |
| `Uniswap/v3-core` | 100 | ⭐ NEW RESERVOIR — shares contributors w/ periphery |
| `MystenLabs/sui` | 100 | 0 new — Xun Li already in DB |
| `aptos-labs/aptos-core` | 100 | 0 new — all corporate/dup |
| `coral-xyz/anchor` | 100 | 0 new — Abhinav Gautam, Ebrahim Eldesoky already in DB |

## Leads inserted
1. Moody Salem — moody.salem@gmail.com — Uniswap Labs engineer (defi/ethereum)
2. Noah Zinsmeister — noahwz@gmail.com — Uniswap Labs engineer (defi/ethereum)
3. Jonas Nick — jonasd.nick@gmail.com — Bitcoin Core / Blockstream
4. Warren Togami — wtogami@gmail.com — early Bitcoin dev / Fedora
5. Chun Kuan Lee — ken2812221@gmail.com — Bitcoin Core
6. Ryan X. Charles — ryanxcharles@gmail.com — early Bitcoin dev
7. Diego Viola — diego.viola@gmail.com — Bitcoin Core
8. Lucas Betschart — lucasbetschart@gmail.com — Bitcoin Suisse
9. Patrick Strateman — patrick.strateman@gmail.com — Bitcoin Core
10. Tiago Carvalho — tmbcarvalho@outlook.com — Solana/Anchor

## Key learnings
- **`Uniswap/v3-periphery` and `Uniswap/v3-core` are PUBLIC and productive** — NOT the same as saturated `uniswap/v4-core` or auth-gated `v4-periphery`. Surface real Uniswap Labs + ecosystem dev emails. ~15+ candidates remain.
- **bitcoin depth 300 > depth 100**: the depth-100 window was exhausted (cycles 2-41), but depth 300 reaches a deeper history layer that was never mined. ~200 commits further back = fresh contributor pool. Use depth 300 (or deeper) for bitcoin going forward; depth 100 is dry.
- **Name-level dedup is mandatory** — email-only dedup would have double-added 10 people (Daniel Larimer, Alex Waters, Calvin Owens, Xun Li, Abhinav Gautam, Ebrahim Eldesoky, Mike Grabowski, James Hilliard, Matthew Zipkin, Steve Lee all exist in DB under different emails). The `idx_people_full_name_lower` functional index makes exact `lower(trim(first_name||' '||last_name))` matching fast.
- Full-table `SELECT lower(first_name||' '||last_name) FROM people.people` dumps FAIL with "terminating connection due to administrator command" (admin statement timeout on 7.2M-row seq scan). Use targeted index-backed queries instead.

## Dedup infrastructure
- `people.emails` has functional index `idx_emails_lower_email` on `lower(email)` — use `WHERE lower(email)=ANY(...)` for email dedup.
- `people.people` has `idx_people_name_lower` on `(lower(first_name), lower(last_name))` and `idx_people_full_name_lower` on `lower(trim(first_name||' '||last_name))`.
