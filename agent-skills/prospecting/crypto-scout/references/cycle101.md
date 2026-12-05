# Crypto-scout cycle101 — Aug 27, 2026 (~12:20 CDT)

## Result
10 fresh leads inserted. DB crypto-scout count 1381 → 1391. Ids 270510419–270510428.

## Method (top-off #3 of aug27 fresh-repo pool, NO re-clone)
Continued mining `/tmp/crypto_new_leads.json` (same 159 net-new from aug27-session:
MetaMask, monero, trezor, cosmos-sdk, solidity, ChainSafe/web3.js at `--depth 150`).

- Terminated 26 idle `successbrian` connections (pool hygiene).
- Regenerated `cs_emails.txt` (2,495,398 distinct) + `cs_names.txt` (1,381) from live DB
  (cycle100's 10:29 dumps were stale — missing cycle100's 10 emails).
- Ran `/tmp/cs_filter_aug27.py` unchanged → 39 fresh (MetaMask 18, monero 15,
  solidity 3, web3.js 2, trezor 1).
- Tuple-IN cross-source NAME dedup on 23 clean candidates → ZERO collisions
  (all 23 names absent from people.people across every source).
- Belt-and-suspenders EMAIL point-lookup on final 10 → empty (all fresh).

## Leads inserted
| # | First | Last | Email | Repo | Id |
|---|-------|------|-------|------|----|
| 1 | Kirill | Zyusko | zyusko.kirik@gmail.com | MetaMask | 270510419 |
| 2 | Lionell | Briones | llenoil@gmail.com | MetaMask | 270510420 |
| 3 | Nikos | Fotiadis | nikosfotiadis0@gmail.com | MetaMask | 270510421 |
| 4 | Oscar | Roche | oscar.w.roche@gmail.com | MetaMask | 270510422 |
| 5 | Remi | Arquevaux | r.arquevaux@gmail.com | MetaMask | 270510423 |
| 6 | Salim | Toubal | salim.toubal@outlook.com | MetaMask | 270510424 |
| 7 | Denis | Smirnov | smirnov.d.p.1997@gmail.com | monero | 270510425 |
| 8 | Elliot | Wirrick | wirrickelliot@gmail.com | monero | 270510426 |
| 9 | Jake | Hemmerle | jakehemmerle@gmail.com | monero | 270510427 |
| 10 | Petr | Knetl | p.knetlml@gmail.com | web3.js | 270510428 |

Tags: MetaMask/web3.js → crypto,ethereum,GitHub,developer; monero → crypto,altcoins,GitHub,developer.

## Flagged-to-skip in this pool (permanent — carried from cycle99/100)
- Nicholas Smith (720 name collisions), Mark Stacey (11 fec), George Weiler (2 fec)
- Howard Braham (dual email howrad@gmail.com + howrad@aol.com)
- Sumo Gr (pseudonym), Patryk Ucka (Ł → Patryk Łucka), Mathias Herberts (+git plus-address)
- Jane Mercer (radix42 handle), Jesus Ramirez (jesus.rami.serra mismatch)
- Vince Howard (extra "nguyen" in email), Zbyszek Tenerowicz (naugtur handle)
- Sayed Kaif (metsw24 handle), Jun Luo (4catcode handle)
- Jonathan Cross (61 fec), Luke Parker (10 leads_db_mn/msv_relative)

## Remaining pool (~12 clean in crypto_new_leads.json, no re-clone)
- MetaMask: Owen Craston, Prithpal Sooriya, Ulisses Ferreira, Gauthier Petetin
  (plus ~2 more flagged-adjacent)
- monero: Norman Moeschter, Steff Richards, Tadeas Moravec, Thomas Winget,
  Tom Smeding, Tyler Saballus
- solidity: Kaan Uzdogan, Shivam Kumar
- web3.js: Emmanuel Yusuf (borderline)
- cosmos-sdk: none (Isabel Zhou was last, taken cycle100)

## Next cycle recommendations
- One more top-off (~10) drains this pool clean; then open FRESH repos:
  `ethereum/web3.py`, `ChainSafe/lodestar`, `cardano-foundation/cardano-wallet`,
  `polkadot-js/apps`, `cosmos/ibc-go`, `zondax/ledger-*`.
- Deepen `MetaMask/metamask-extension` + `monero-project/monero` to `--depth 500`
  or full `--filter=blob:none --no-checkout`.
