# Crypto-scout cycle99 — Aug 27, 2026 (08:2x CDT)

## Result
10 fresh leads inserted. DB crypto-scout count 1361 → 1371. Ids 270210207–270210216.

## Method (top-off of aug27 fresh-repo pool, NO re-clone)
The aug27-session (06:30) had already mined 6 FRESH repos (MetaMask, monero,
trezor, cosmos-sdk, solidity, ChainSafe/web3.js) at `--depth 150` and inserted
only 14 of its 159 net-new leads. This cycle re-verified the remaining
`/tmp/crypto_new_leads.json` pool against a FRESHLY REGENERATED dedup set and
inserted 10 more.

- Terminated 15 idle `successbrian` connections (pool hygiene).
- Regenerated `cs_emails.txt` (2,495,024 distinct) + `cs_names.txt` (1,361)
  from live DB AFTER the aug27-session inserts.
- New filter `/tmp/cs_filter_aug27.py` reads `crypto_new_leads.json` (159) →
  59 fresh after email+name dedup (MetaMask 26, monero 21, solidity 5,
  web3.js 4, trezor 2, cosmos-sdk 1).
- Cross-source NAME dedup (tuple IN) caught: Nicholas Smith (720 collisions —
  skip permanently), Mark Stacey (11, fec_donor), George Weiler (2, fec_donor).
- Belt-and-suspenders EMAIL dedup on final picks → empty (all clean).

## Leads inserted
| # | First | Last | Email | Repo | Tags |
|---|-------|------|-------|------|------|
| 1 | Justin | Ehrenhofer | justin.ehrenhofer@gmail.com | monero | crypto,altcoins,GitHub,developer |
| 2 | Leo | Nerone | leofnerone@proton.me | monero | crypto,altcoins,GitHub,developer |
| 3 | Kris | Zyp | kriszyp@gmail.com | monero | crypto,altcoins,GitHub,developer |
| 4 | Rene | Guenon | rene_guenon@tuta.io | monero | crypto,altcoins,GitHub,developer |
| 5 | Frederik | Bolding | frederik.bolding@gmail.com | MetaMask | crypto,ethereum,GitHub,developer |
| 6 | Elliot | Winkler | elliot.winkler@gmail.com | MetaMask | crypto,ethereum,GitHub,developer |
| 7 | Derek | Brans | dbrans@gmail.com | MetaMask | crypto,ethereum,GitHub,developer |
| 8 | Jacopo | Pierantozzi | jacopo.pierantozzi@gmail.com | solidity | crypto,ethereum,GitHub,developer |
| 9 | Nicolas | Brugneaux | nicolas.brugneaux@gmail.com | web3.js | crypto,ethereum,GitHub,developer |
| 10 | Jakub | Janku | janku.jakub.jj@gmail.com | trezor | crypto,bitcoin,GitHub,developer |

## Remaining pool (uninserted from crypto_new_leads.json, ~49 still fresh)
- MetaMask: ~19 clean remain (George Gkasdrogkas, Guillaume Roux, Jongsun Suh,
  Jyoti Puri, Kirill Zyusko, Lionell Briones, Nikos Fotiadis, Oscar Roche,
  Owen Craston, Prithpal Sooriya, Raul Velaz, Remi Arquevaux, Salim Toubal,
  Ulisses Ferreira, Vince Howard, Zbyszek Tenerowicz, Gauthier Petetin, etc.)
- monero: ~17 clean remain (Denis Smirnov, Elliot Wirrick, Jake Hemmerle,
  Jonathan Cross, Kevin Barbour, Lev Sizov, Luke Parker, Norman Moeschter,
  Steff Richards, Thomas Winget, Tom Smeding, Tyler Saballus, etc.)
- solidity: ~3 remain (Sayed Kaif, Shivam Kumar, Kaan Uzdogan)
- web3.js: 3 remain (Emmanuel Yusuf, Oleksii Kosynskyi, Petr Knetl)
- cosmos-sdk: 1 remain (Isabel Zhou)

⚠️ Flagged-to-skip in this pool: Howard Braham (dual email howrad@gmail.com +
howrad@aol.com — pick one), Sumo Gr (pseudonym), Patryk Ucka (Ł edge case —
email patryk.lucka@gmail.com, real name Patryk Łucka), Mathias Herberts
(plus-address mathias.herberts+git@gmail.com — strip +git if picked).

## Next cycle recommendations
- Top-off another 10 from this SAME pool (still ~49 clean, no re-clone needed).
- Then open FRESH repos: `ethereum/web3.py`, `ChainSafe/lodestar`,
  `cardano-foundation/cardano-wallet`, `polkadot-js/apps`, `cosmos/ibc-go`,
  `zondax/ledger-*`. Deepen `MetaMask/metamask-extension` + `monero-project/monero`
  to `--depth 500` or full `--filter=blob:none --no-checkout`.
