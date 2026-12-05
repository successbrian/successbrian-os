# Crypto Scout — Cycle 49 (Aug 14, 2026)

## Result: 14 leads, DB 795→809 people (1 email-skip: Leechael Yim already in DB under another source)

## Repos cloned (direct clone, depth 100/200, zero API usage)

| Repo | Depth | Yield | Status |
|------|-------|-------|--------|
| `btcsuite/btcd` | 200 | 8 leads | ~12 remaining — still the top reservoir |
| `rust-bitcoin/rust-bitcoin` | 200 | 2 leads | ~13 remaining |
| `CosmWasm/cw-plus` | 200 | 3 leads | ~12 remaining |
| `interlay/interbtc` | 100 | 3 leads | ⭐ NEW (unmined) — ~3 remaining |
| `Phala-Network/phala-blockchain` | 100 | 2 leads | ⭐ NEW (unmined) — ~4 remaining |
| `AstarNetwork/Astar` | 100 | 0 picked | ⭐ cloned but low yield this pass — corporate @astar.network mostly |
| `CosmWasm/wasmd` | 100 | 0 picked | exhausted depth-100 (cycle48 took Donn Pawelek) |
| `neutron-org/neutron-sdk` | 100 | 0 picked | remaining candidates = yandex.ru / repeated-email junk |

## Leads inserted (14)

| Name | Email | Repo | Tags |
|------|-------|------|------|
| Johan Halseth | johanth@gmail.com | btcd | crypto,bitcoin,lightning,developer |
| Wilmer Paulino | wilmer.paulino@gmail.com | btcd | crypto,bitcoin,lightning,developer |
| Keagan McClelland | keagan.mcclelland@gmail.com | btcd | crypto,bitcoin,developer |
| Brian Stafford | buck54321@gmail.com | btcd | crypto,bitcoin,developer |
| Iskander Sharipov | quasilyte@gmail.com | btcd | crypto,bitcoin,developer |
| Hang Yin | h4x3rotab@gmail.com | Phala | crypto,polkadot,developer |
| Dominik Harz | dominik.harz@gmail.com | interlay | crypto,bitcoin,defi,developer |
| Greg Hill | gregorydhill@outlook.com | interlay | crypto,bitcoin,defi,developer |
| Sander Bosma | sanderbosma@gmail.com | interlay | crypto,bitcoin,defi,developer |
| Alexey Gradoboev | alexey.gradoboev@protonmail.com | rust-bitcoin | crypto,bitcoin,developer |
| Gustavo Chain | gchain@pm.me | btcd | crypto,bitcoin,developer |
| Shashank Goyal | shashankgoyal095@gmail.com | cw-plus | crypto,cosmos,developer |
| Wilson Louie | spacepotahto@gmail.com | cw-plus | crypto,cosmos,developer |
| Mauro Lacy | mauro@lacy.com.es | cw-plus | crypto,cosmos,developer |

## Notable picks
- **Johan Halseth** — lnd (Lightning) maintainer, "halseth". High value.
- **Wilmer Paulino** — lnd maintainer, "wpaulino". High value.
- **Keagan McClelland** — Bitcoin Core contributor (SIGHASH_ANYPREVOUT).
- **Hang Yin** — Phala Network founder/core dev (polkadot confidential computing).
- **Dominik Harz** — Interlay co-founder/CTO (Bitcoin DeFi bridge).
- **Greg Hill** — Interlay CTO/founder.
- **Mauro Lacy** — Confio (CosmWasm) engineer.
- 2 ProtonMail/PM leads (Gradoboev, Chain).

## Pitfalls / notes this cycle
- **Parachain repos ARE cloneable now:** `interlay/interbtc`, `Phala-Network/phala-blockchain`, `AstarNetwork/Astar` all cloned fine (previously feared auth-gated like moonbeam sub-repos). Only jup-ag/raydium/tensor/bonfida/phantom/polymerdao/moonbeam remain auth-gated.
- **`AstarNetwork/Astar` low yield:** mostly corporate @astar.network emails. Low priority for re-mine.
- **`neutron-org/neutron-sdk` exhausted:** remaining candidates are yandex.ru addresses + repeated-email junk (`programmer10110@gmail.com` x4). Retire at depth 100.
- **icloud Hide-My-Email filter refinement needed:** `06.poems_races@icloud.com` passed because local-part `06` is only 2 chars (filter requires >2). Manually skip garbage icloud local parts with leading digits.
- **Lowercase git-config names leak through:** `otc group`, `cui fliter`, `oyindamola oladapo` passed the name filter (first char isalpha but lowercase). Add "first name must be Titlecase" rule for non-ProtonMail names, OR title-case then re-evaluate. These were manually skipped.

## Next cycle (cycle50) recommendations
1. **`btcsuite/btcd`** depth 300 — still ~12 remaining, top reservoir.
2. **`rust-bitcoin/rust-bitcoin`** depth 300 — ~13 remaining.
3. **`CosmWasm/cw-plus`** depth 300 — ~12 remaining (Confio team still has uncontacted members).
4. **More Substrate parachains:** `Phala-Network/phala-blockchain` depth 200, `interlay/interbtc` depth 200, plus new: `AcalaNetwork/acala` depth 200, `moonbeam-foundation/moonbeam` sub-repos if cloneable.
5. **Try unmined ecosystems:** `subquery/subql`, `zeitgeistpm/zeitgeist`, `centrifuge/pools` (Polkadot DeFi), `Statemint`/`paritytech/polkadot-sdk` sub-repos.
