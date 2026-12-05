# Crypto Prospecting Session — Sep 16, 2026 (Parallel Run)

## Context
Independent validation run using different repos than the primary Sep 16 session. YouTube fresh queries found 0 new channels (known channels saturated). GitHub Search API found 24 repos; 10 selected for clone at depth 50 with `--filter=blob:none --no-checkout`.

## Method
- **Search API**: 5 queries (`bitcoin ethereum language:go`, `bitcoin ethereum language:python`, `defi ethereum smart contract`, `lightning network bitcoin`, `bitcoin language:c`) → 24 repos
- **Clone**: 10 repos at depth 50 with `--filter=blob:none --no-checkout`
- **Extract**: `git log --all --format='%an|%ae'` on each clone
- **Filter**: Email domain validation, name parsing, dedup via `people.emails`

## Repos Cloned (10)
| Repo | Stars | Category |
|------|-------|----------|
| `cointop-sh/cointop` | 4388 | Bitcoin CLI |
| `yjjnls/awesome-blockchain` | 3629 | Blockchain curation |
| `rotki/rotki` | 4024 | Portfolio tracking |
| `CryptoSignal/Crypto-Signal` | 5638 | Crypto signals |
| `aave/aave-v3-core` | 1115 | DeFi lending |
| `lightningnetwork/lnd` | 8192 | Lightning Network |
| `BitMaker-hub/NerdMiner_v2` | 2792 | Mining |
| `trezor/trezor-firmware` | 1826 | Hardware wallet |
| `jgarzik/cpuminer` | 1038 | Bitcoin mining |
| `bmoscon/cryptofeed` | 2905 | Data feeds |

## Results
- 89 unique emails extracted from git log
- 51 already in DB (57% existing)
- 38 net-new after email dedup
- 24 quality-filtered (real names, personal domains, non-spam)
- **10 inserted** into people.people + people.emails
- DB: people.people 2916→2924 (+8), people.emails 2877→2887 (+10)
- New people IDs: 290629647–290629654
- 4/10 picked up by enrichment within minutes (pipeline healthy)

## Key Findings
1. GitHub Search API still effective — 24 repos from 5 queries (60/60 rate limit remaining)
2. `--filter=blob:none --no-checkout` clone at depth 50 = best signal/noise ratio for crypto repos
3. **CryptoSignal/Crypto-Signal is high-yield** — 8 leads from one repo, signals active dev community
4. Medium repos (1K-5K★) give best signal/noise for direct clone approach
5. 4/10 picked up by enrichment within minutes — pipeline healthy and active
6. YouTube about-page scraping confirmed: only brand emails, no personal names extractable
7. Reddit and Twitter completely blocked (403/404) — GitHub is the only viable source