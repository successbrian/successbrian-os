# Crypto Scout — Cycle44 (Aug 13, 2026)

**Result: 14 net-new leads. DB: 752 → 766 (people).**

## Strategy: fresh ecosystem discovery + bitcoin depth 300 re-mine

Mature niche (cycle44). Skipped GitHub API (17/60 rate left, reset far off). All direct clones. Introduced 4 BRAND-NEW reservoirs never mined in 43 prior cycles:

| Repo | Depth | Result |
|------|-------|--------|
| `bitcoin/bitcoin` | 300 | ✅ 3 leads (340 candidates remain — fresh layer still large) |
| `rust-bitcoin/rust-bitcoin` | 50 | ✅ 4 leads (8 candidates → ~4 remaining) |
| `openzeppelin/openzeppelin-contracts` | 100 | ✅ 3 leads (4 candidates → ~1 remaining; deeper depth may surface more) |
| `vyperlang/vyper` | 50 | ✅ 2 leads (3 candidates → ~1 remaining) |
| `ethereum/solidity` | 50 | ✅ 1 lead (9 candidates → ~8 remaining — LARGEST fresh non-bitcoin reservoir) |
| `Uniswap/v3-core` | 200 | 0 picked (2 candidates: Lint Action=bot, Marlon Sarkor=@uniswap.org corporate) |
| `Uniswap/v3-periphery` | 200 | 1 lead (Jordan Frankfurt; Will Pote=@uniswap.org corporate, Nicolas Chamo kept for later) |

## 14 inserted leads

| ID | Name | Email | Repo |
|----|------|-------|------|
| 236632312 | Hadrien Croubois | hadrien.croubois@gmail.com | openzeppelin-contracts |
| 236632313 | Ernesto García | ernestognw@gmail.com | openzeppelin-contracts |
| 236632314 | Akshay Tarpara | akpatel0618@gmail.com | openzeppelin-contracts |
| 236632315 | Ismail Daif | ismail.daif@pm.me | rust-bitcoin |
| 236632316 | Jamil Lambert | Jamil.Lambert@proton.me | rust-bitcoin |
| 236632317 | Martin Habovstiak | martin.habovstiak@gmail.com | rust-bitcoin |
| 236632318 | Alexey Gradoboev | alexey.gradoboev@gmail.com | rust-bitcoin |
| 236632319 | Quentin Bernet | quentin.bernet@bluewin.ch | vyper |
| 236632320 | Harry Kalogirou | harry@kalogirou.net | vyper |
| 236632321 | Jordan Frankfurt | jordanwfrankfurt@gmail.com | Uniswap/v3-periphery |
| 236632322 | Matheus Aguiar | matheus.pit@gmail.com | ethereum/solidity |
| 236632323 | Jordan Baczuk | jordan.baczuk@gmail.com | bitcoin/bitcoin |
| 236632324 | Federico Bond | federicobond@gmail.com | bitcoin/bitcoin |
| 236632325 | Nick Bosma | nick.bosma@gmail.com | bitcoin/bitcoin |

## Key discoveries

1. **Language/compiler + standard-library repos are UNMINED gold.** `ethereum/solidity`, `vyperlang/vyper`, `rust-bitcoin/rust-bitcoin`, `openzeppelin/openzeppelin-contracts` — none appeared in 43 prior cycles. These are the "boring" infra repos adjacent to the protocol repos that got all the attention. They surface individual devs (not corporate employees) with high-signal personal/ProtonMail emails.

2. **2 ProtonMail leads from rust-bitcoin** (Ismail Daif @pm.me, Jamil Lambert @proton.me) — consistent with the crypto-native signal.

3. **`id` column now has a DEFAULT sequence.** `people.people.id` = `nextval('people.people_id_seq')`. The old "NO DEFAULT sequence — must pass explicit id" pitfall is RESOLVED. The task's plain `INSERT ... (first_name,last_name,source,tags,status)` works without explicit id. Still used a DO block with `RETURNING id INTO pid` for clean person→email linking.

4. **Bot/corporate filter catches:** "Lint Action" (lint-action@samuelmeuli.com — CI bot), "Julio Cesar" (@mac.home — .home local TLD), "Mate Soos @ Argot" (name suffix artifact), @uniswap.org/@ethereum.org corporate emails all filtered correctly.

## Next cycle repos

- `ethereum/solidity` depth 100-200 (~8 candidates remaining, largest fresh reservoir) — TOP PRIORITY
- `bitcoin/bitcoin` depth 300 (340 candidates remaining)
- `openzeppelin/openzeppelin-contracts` depth 300 (deepen — only 15 authors at depth 100, deeper will surface more)
- `rust-bitcoin/rust-bitcoin` depth 200 (~4 remaining at depth 50)
- New adjacencies to probe: `ethereum/remix-project`, `vyperlang/*` sub-repos, `bitcoinjs/bitcoinjs-lib`, `btcsuite/btcd`, `ethereumjs/ethereumjs-monorepo`, `paritytech/polkadot-sdk` sub-repos, `openzeppelin/openzeppelin-upgrades`
