# Sep 4, 2026 — Crypto Scout Fresh Repo Cycle

**Context**: Production 60-repo pool saturated (~76% name collision). Mined 10 NEW repos via GitHub Search API (9 calls remaining) → parallel direct clone → 10 prospects in 14.1s.

## Repos Mined (NOT in production pool)
| Repo | Stars | Category |
|------|-------|----------|
| fedimint/fedimint | 695 | Bitcoin Rust federation |
| spesmilo/electrum | 8,579 | Lightning wallet |
| lnbits/lnbits | 1,235 | Lightning accounts |
| anza-xyz/solana-sdk | 256 | Solana tooling |
| crypto-org-chain/cronos | 336 | DeFi chain |
| lifinance/contracts | 212 | Cross-chain DeFi |
| toneloc/stable-channels | 125 | Lightning channels |
| lukechilds/anzen | 63 | Bitcoin Rust |
| otter-sec/anchor | 5,127 | Solana/Aptos framework |
| RoboSats/robosats | 1,030 | P2P Lightning exchange |

## Pipeline
1. GitHub Search API (9/60 calls): `bitcoin language:rust`, `defi ethereum language:go`, `bitcoin lightning language:python`, `ethereum smart-contract defi language:typescript`, `solana program language:rust`
2. SCAM_WORDS filter applied to repo names (drain, fake, flash, scalper, sniper, lp-bot, fake-balance, checker, sender, tonkeeper, robinhood, polymarket, usdt, trx, flashloan, ai-trade-bot, drainer)
3. Parallel clone (ThreadPoolExecutor, 5 workers) — depth 100
4. Commit author extraction: 117 raw authors → 65 valid names
5. Targeted email dedup (IN-list): 27 dupes removed → 38
6. Name collision check (point-lookup): 13 collisions (Joe Caulfield, Sam Kim, Roman Zeyde, etc.) → 25
7. Selection: 2 ProtonMail priority + alphabet diversity → 10
8. CTE atomic insertion + JOIN verification

## Results
- **10 prospects inserted** (IDs 288604265–288604274)
- 2 ProtonMail (privacy-conscious tag)
- All 10 verified via independent JOIN query
- DB crypto-scout: 2,387 → 2,397

## Script Used
`/tmp/crypto_scout_fresh.py` — one-off parallel implementation. Production script `crypto_scout_targeted_cycle.py` clones sequentially (~1000s). Parallel clone reduces Step 1 to ~12s.

## Key Takeaway
Fresh-repo mining via GitHub Search API + parallel direct clone is the leverage point when legacy pool saturates. API cost: ~5-10 calls per cycle. Yield: 10 clean leads in <15s.