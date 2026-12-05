# Crypto-scout cycle100 — Aug 27, 2026 (~10:30 CDT)

## Result
10 fresh leads inserted. DB crypto-scout count 1371 → 1381. Ids 270211841–270211850.

## Method (top-off #2 of aug27 fresh-repo pool, NO re-clone)
Continued mining `/tmp/crypto_new_leads.json` (159 net-new from the aug27-session:
MetaMask, monero, trezor, cosmos-sdk, solidity, ChainSafe/web3.js at `--depth 150`;
cycle99 already took 10, ~49 clean remained).

- Terminated 26 idle `successbrian` connections (12 idle + 7 idle-in-transaction + others).
- Regenerated `cs_emails.txt` (2,495,257 distinct) + `cs_names.txt` (1,371) from live DB.
  ⭐ cs_emails.txt grew ~233 distinct since cycle99's 08:27 dump — always regenerate,
  do NOT trust on-disk dumps even 2 hours old.
- Ran `/tmp/cs_filter_aug27.py` unchanged → 49 fresh (MetaMask 23, monero 17,
  solidity 4, web3.js 3, cosmos-sdk 1, trezor 1).
- Tuple-IN cross-source NAME dedup on 25 candidates flagged:
  Jonathan Cross (61, fec_donor_*), Luke Parker (10, leads_db_mn/msv_relative) → skipped.
- Belt-and-suspenders EMAIL point-lookup on final 10 → empty (all fresh).

## Leads inserted
| # | First | Last | Email | Repo | Id |
|---|-------|------|-------|------|----|
| 1 | Oleksii | Kosynskyi | oleksii.kosynskyi@gmail.com | web3.js | 270211841 |
| 2 | George | Gkasdrogkas | georgegkas@gmail.com | MetaMask | 270211842 |
| 3 | Guillaume | Roux | guillaumeroux123@gmail.com | MetaMask | 270211843 |
| 4 | Jongsun | Suh | jongsun.suh@icloud.com | MetaMask | 270211844 |
| 5 | Jyoti | Puri | jyotipuri@gmail.com | MetaMask | 270211845 |
| 6 | Raul | Velaz | raulvelaz@protonmail.com | MetaMask | 270211846 |
| 7 | Isabel | Zhou | isabelxzhou@gmail.com | cosmos-sdk | 270211847 |
| 8 | Kevin | Barbour | kevinbarbourd@gmail.com | monero | 270211848 |
| 9 | Lev | Sizov | levsizov2015@outlook.com | monero | 270211849 |
| 10 | Tilak | Madichetti | tilak.madichetti@gmail.com | solidity | 270211850 |

Tags: crypto + ecosystem (ethereum/cosmos/altcoins) + GitHub + developer.

## Flagged-to-skip in this pool (permanent)
- Nicholas Smith (720 name collisions), Mark Stacey (11 fec), George Weiler (2 fec)
- Howard Braham (dual email howrad@gmail.com + howrad@aol.com)
- Sumo Gr (pseudonym), Patryk Ucka (Ł edge case → real name Patryk Łucka)
- Mathias Herberts (plus-address mathias.herberts+git@gmail.com)
- Jane Mercer (radix42@gmail.com — handle/mismatch), Jesus Ramirez (jesus.rami.serra mismatch)
- Vince Howard (email has extra "nguyen"), Zbyszek Tenerowicz (naugtur handle)
- Sayed Kaif (metsw24 handle), Jun Luo (4catcode handle)

## Remaining pool (~39 clean in crypto_new_leads.json, no re-clone)
- MetaMask: ~15 clean remain (Nikos Fotiadis, Oscar Roche, Remi Arquevaux, Salim Toubal,
  Gauthier Petetin, Kirill Zyusko, Ulisses Ferreira, Owen Craston, Lionell Briones, etc.)
- monero: ~12 clean remain (Elliot Wirrick, Jake Hemmerle, Norman Moeschter, Tom Smeding,
  Tyler Saballus, Tadeas Moravec, Denis Smirnov, Thomas Winget, Steff Richards, etc.)
- web3.js: Petr Knetl (p.knetlml@gmail.com) + Emmanuel Yusuf (emaz4me@gmail.com, borderline)
- solidity: Kaan Uzdogan (kaanuzdogan@hotmail.com) + Shivam Kumar (shivamkingkumar5@gmail.com)
- cosmos-sdk: none left (Isabel Zhou was the last)

## Next cycle recommendations
- Top-off another ~10 from this SAME pool (still ~39 clean, no re-clone).
- Then open FRESH repos: `ethereum/web3.py`, `ChainSafe/lodestar`,
  `cardano-foundation/cardano-wallet`, `polkadot-js/apps`, `cosmos/ibc-go`,
  `zondax/ledger-*`. Deepen `MetaMask/metamask-extension` + `monero-project/monero`
  to `--depth 500` or full `--filter=blob:none --no-checkout`.
