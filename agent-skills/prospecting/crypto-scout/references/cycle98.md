# Crypto-scout cycle98 — Aug 27, 2026 (04:50 CDT)

## Result
10 fresh leads inserted. DB crypto-scout count 1337 → 1347. Ids 270043833–270043842.

| # | First | Last | Email | Repo | Tags |
|---|-------|------|-------|------|------|
| 1 | Nikita | Kozhemyakin | enginegl.ec@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 2 | Omer | Irmak | omerfirmak@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 3 | Shivam | Sandbhor | shivam.sandbhor@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 4 | Sina | Mahmoodi | itz.s1na@gmail.com | bnb-bsc | crypto,bnb,GitHub,developer |
| 5 | Jan | Bevers | janbevers87@gmail.com | 0x-protocol | crypto,defi,0x,GitHub,developer |
| 6 | Piotr | Janosz | janosz128@gmail.com | 0x-protocol | crypto,defi,0x,GitHub,developer |
| 7 | Patrick | Dowell | patrick.dowell@gmail.com | 0x-protocol | crypto,defi,0x,GitHub,developer |
| 8 | Jos | Dehaes | jos.dehaes@gmail.com | aptos-core | crypto,aptos,GitHub,developer |
| 9 | Taras | Pankiv | teenu4k@gmail.com | aptos-core | crypto,aptos,GitHub,developer |
| 10 | Ivan | Kapeykin | 5349983@gmail.com | aptos-core | crypto,aptos,GitHub,developer |

## Method
- Regenerated both dedup dumps from live DB first (cs_emails.txt 2,494,423 distinct + cs_names.txt 1337 — this time cs_names.txt MATCHED live crypto-scout count exactly, no stale-dump drift).
- Terminated 18 idle `successbrian` connections before regeneration (pool hygiene).
- Reused cycle83 author dumps in `/tmp/cs83_authors/` (no re-clone). Ran `cs_filter_with_monero.py`.
- Fresh dump `/tmp/cs_fresh_cycle98.txt` = 90 total: bnb-bsc 36, 0x-protocol 14, aptos-core 34, monero 4, safe-contracts 2, rippled 0, radix-scrypto 0, hedera 0.
- Live cross-source NAME dedup against full `people.people` (tuple `(lower(first_name), lower(last_name)) IN (...)` — fast indexed path).
- Belt-and-suspenders EMAIL dedup against `people.emails` for the final 10 (returned empty).

## Cross-source collisions caught (skip in future)
- **Phillip Edwards** — 147 collisions (fec_donor 2008/2010/2014/2022, msv_relative, thatsthem_relative, unified_agents|ca_dre_roster). Very common name — SKIP PERMANENTLY.
- **Kevin Liao** — fec_donor (10) + msv_relative (23) + unified_agents (4). Skip.
- **Long Nguyen** — massive: fec_donor (1,089+) + msv_relative (613) + multiple city searches. Skip permanently.
- **Michael Zhu** — fec_donor (14). Skip.
- Known recurring (from prior cycles): Domino Valdano, Ian Norden, Jeffery Walsh, Joe Chen, Kim Persson, Stephen Guo, James Kao (fec); Pedro Gomes, Ryan Chow, Tristan King, Josh Rose (msv_relative); Ha Dang/Ha Ang (cross-repo dvietha@gmail.com); Ukasz Zimnoch (Ł not decomposed); Junha Park (dual emails); Ryan Lee (gibberish); Weiliang Li (novelty); Fabio B (initial-only); Zhiltsov Nick (Last-First); Np Hardass + Lza Menace (monero pseudonyms); Tomer Work (tomer.tzadok.work → false "Work" surname, real name Tomer Tzadok).

## Remaining pools (estimate)
- bnb-bsc: ~28 clean remain (36 fresh − 4 picked − 8 known skips) — still richest.
- 0x-protocol: ~6 clean remain — nearly exhausted, deprioritize.
- aptos-core: ~25 clean remain (but heavy with ambiguous Chinese/Korean surname-order names).
- monero: 0 real remain (all 4 fresh are pseudonyms/false-name).

## Next cycle recommendations
- Top-off bnb-bsc + aptos-core from existing dumps (still ~50 clean combined).
- OPEN A FRESH REPO: unmined L1 candidates — `stacks-network/stacks-core` (~12 remain), `onflow/flow-go` (~25 remain), or `casper-network/casper-node`. `dfinity/ic` already retired (corporate-only).
