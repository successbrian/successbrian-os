# Crypto Scout — Cycle 48 (Aug 14, 2026)

## Result: 10 leads, DB 785→795 people / 813→823 emails

## Repos cloned (direct clone, depth 100, zero API usage)

| Repo | Authors | Yield | Status |
|------|---------|-------|--------|
| `CosmWasm/cw-plus` | 63 | ⭐ LARGE unmined reservoir | ~15+ remaining — TOP PRIORITY next cycle |
| `CosmWasm/wasmd` | 24 | 1 lead (Donn Pawelek) | ~8 remaining |
| `neutron-org/neutron-sdk` | 27 | 1 lead (Albert Andrejev) | ~8 remaining |
| `moonbeam-foundation/moonbeam` | 8 | 1 lead (Manuel Mauro ⚡ProtonMail) | small pool, ~2 remaining |
| `AcalaNetwork/acala` | 11 | 1 lead (Kutsal Kaan Bilgin) | small pool, ~3 remaining |
| `btcsuite/btcd` | 103 | 3 leads | ~20 remaining |
| `rust-bitcoin/rust-bitcoin` | 86 | 3 leads | ~15 remaining |
| `coral-xyz/anchor` | 27 | 0 picked (mostly in DB) | ~2 remaining |
| `polymerdao/polymer` | — | ❌ AUTH-GATED | clone fails "could not read Username" |

## Leads inserted (10)

| Name | Email | Repo | Tags |
|------|-------|------|------|
| Jonathan Chappelow | chappjc@protonmail.com | btcsuite/btcd | crypto,bitcoin,developer |
| Hristo Georgiev | hristo.gg@proton.me | btcsuite/btcd | crypto,bitcoin,developer |
| Manuel Mauro | manuel.mauro@protonmail.com | moonbeam | crypto,polkadot,developer |
| Tobin C. Harding | me@tobin.cc | rust-bitcoin | crypto,bitcoin,developer |
| Rob Netzke | rob.netzke@gmail.com | rust-bitcoin | crypto,bitcoin,developer |
| Marco Peereboom | marco@peereboom.us | btcsuite/btcd | crypto,bitcoin,developer |
| Nadav Ivgi | nadav@shesek.info | rust-bitcoin | crypto,bitcoin,developer |
| Albert Andrejev | albert.andrejev@gmail.com | neutron-sdk | crypto,cosmos,developer |
| Kutsal Kaan Bilgin | kutsalbilgin@gmail.com | acala | crypto,polkadot,developer |
| Donn Pawelek | donnpawelek@gmail.com | wasmd | crypto,cosmos,developer |

## Notable picks
- **Marco Peereboom** — btcd co-founder (marco@peereboom.us, name matches domain)
- **Jonathan Chappelow** — long-time btcd maintainer (chappjc)
- **Nadav Ivgi** — known Bitcoin dev "shesek"
- **Tobin C. Harding** — rust-bitcoin maintainer "tcharding"
- **Rob Netzke** — rust-bitcoin maintainer "rustaceanrob"
- 3 ProtonMail leads (privacy-conscious crypto natives)

## Pitfalls hit this cycle
- **Name-variant dedup still leaks:** `Andrew Zavgorodny` (oopcode@yandex.ru, neutron-sdk) = `Andrei Zavgorodnii` already in DB from cycle30 neutron. Different spelling + different email → passed email dedup AND normalized-name dedup (`"andrew zavgorodny"` ≠ `"andrei zavgorodnii"`). Caught manually. **Fix for future:** add first-name-fuzzy matching (Andrew/Andrei, etc.) to the filter, or a manual review pass on yandex.ru / non-personal-domain emails.
- **`.home` / `.local`-style unreachable domains:** `Julio Cesar <juliocesar@mac.home>` — the filter blocks `.local`/`.lan` but NOT `.home`. Mac hostname email, unreachable. Add `.home` to the blocklist.
- **icloud.com anonymized throwaways:** `71spates.bravest@icloud.com`, `peeps.13.effects@icloud.com`, `dashes_glop.1p@icloud.com`, `vinyls-behest.2f@icloud.com` — Apple "Hide My Email" style throwaways with garbage names. These pass the name filter (2 words) but are spam. Skip icloud.com addresses with random dot-separated local parts.

## Next cycle (cycle49) recommendations
1. **`CosmWasm/cw-plus`** — 63 authors, largest new reservoir, ~15+ remaining. Deepen to depth 200.
2. **`btcsuite/btcd`** depth 200 — 103 authors at depth 100, ~20 remaining.
3. **`rust-bitcoin/rust-bitcoin`** depth 200 — 86 authors, ~15 remaining.
4. **Substrate parachains (unmined):** `Phala-Network/phala-blockchain`, `interlay/interbtc`, `AstarNetwork/Astar`, `moonbeam-foundation/moonbeam` sub-repos.
5. **CosmWasm/wasmd + neutron-sdk** — ~8 remaining each.
