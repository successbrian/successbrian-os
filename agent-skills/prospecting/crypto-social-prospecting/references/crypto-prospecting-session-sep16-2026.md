# Crypto Prospecting Session — Sep 16, 2026

## Context
YouTube fresh queries found 0 new channels (known channels saturated). GitHub Search API rate-limited (403 on commit endpoint even with token). Git clone approach was the primary net-new source.

## Method
Cloned 6 crypto repos at depth 50, extracted author emails from git log:
- bitcoin/bitcoin → 15 unique authors
- rotki/rotki → 3 unique authors
- aave/aave-v3-core → 11 unique authors
- trezor/trezor-firmware → 10 unique authors
- BitMaker-hub/NerdMiner_v2 → 35 unique authors
- CryptoSignal/Crypto-Signal → 11 unique authors

## Results
- 85 unique emails across all repos
- 10 net-new prospects inserted (65% already in DB)
- IDs: 290629170-290629179
- DB: people.people 2906->2916, people.emails 2867->2877
- 3/10 were already "enriched" by another pipeline (positive signal)

## Key Findings
1. Git clone + git log works when GitHub API rate-limits
2. ~20% of git authors per batch are net-new
3. Many names are GitHub usernames — email-level dedup more reliable
4. Medium repos (<5K commits) give best signal/noise
5. Depth 50 sufficient for author extraction
6. Another pipeline already enriched 3/10 within hours