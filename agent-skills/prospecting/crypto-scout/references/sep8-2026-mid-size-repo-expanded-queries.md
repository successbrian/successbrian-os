# Mid-Size Repo Atom+.patch — Expanded Query Bank (Sep 8, 2026)

## Session Summary
Legacy 60-repo clone pool fully saturated (0% yield Sep 6-8). Ran mid-size repo Atom+.patch technique with expanded query bank.

## Query Bank (10 queries, 81 unique repos)
| Query | Repos Found | Notes |
|-------|-------------|-------|
| `bitcoin stars:10..100` | 10 | Original baseline |
| `ethereum stars:10..100` | 10 | Strong yield |
| `defi stars:10..100` | 10 | Good ecosystem coverage |
| `lightning stars:10..100` | 10 | Lightning-specific tooling |
| `solana stars:10..100` | 10 | Solana ecosystem |
| `cosmos stars:10..100` | 10 | Cosmos SDK app chains |
| `rust bitcoin stars:10..100` | 10 | Rust Bitcoin/Lightning |
| `web3 stars:10..100` | 10 | General Web3 tooling |
| `smart contract stars:10..100` | 10 | Smart contract frameworks |
| `blockchain stars:10..100` | 10 | Generic blockchain |
| `cryptocurrency stars:10..100` | 10 | Broad crypto term |

**Total unique repos: 81** (deduplicated from 100 raw)

## High-Yield Repos This Session
| Repo | Candidates | Notes |
|------|------------|-------|
| ethereum-optimism/superchain-ops | 2 | OP Stack infra |
| summa-tx/coins | 1 | Cross-chain bridge |
| thirdweb-dev/python-sdk | 2 | Web3 dev toolkit |
| maccy10/definitivemacadmins | 4 | Mac admin tooling |
| khrj/repl.deploy | 15 (mostly Renovate bot) | 1 human: Khushraj Rathod |
| davidshares/Lightning-Network | 15 | Lightning tooling |
| build-with-groq/groq-subtitle-generator | 8 | AI tooling |
| bonsol-collective/bonsol | 10 | Solana ecosystem |
| gianlucamazza/solana-mmaker | 9 | Solana market making |

## Pipeline Stats
- 81 repos discovered → 40 processed (time limit)
- 77 raw candidates → 17 after email dedup
- 12 after validation (email + name filters)
- 3 emails already in DB (Jonathan Lei, David Shares, Matt Solomon)
- 9 after DB email dedup → 9 after name collision check (source-specific)
- **9 net-new inserts** (IDs 288797959–288797967)

## Key Observations
1. **Star-range queries (10..100) are scam-resistant** — no drainer/fake repos found vs `created:>` fresh queries
2. **Atom feed + .patch is fast** — ~15s per repo, no clone, no rate limit
3. **Solana ecosystem repos yielded 3 clean leads** — bonsol, solana-mmaker
4. **Lightning Network repos yielded 1 clean lead** — davidshares/Lightning-Network
5. **Optimism/OP Stack yielded 1 clean lead** — ethereum-optimism/superchain-ops
6. **Renovate/Dependabot bot commits are common** — filter via BOT_DOMAINS (renovateapp.com added)

## Cron Recommendation
Use this expanded 10-query bank for cron runs. Process 40-50 repos per cycle (2-3 min). Expect 8-12 clean leads per cycle when legacy pool is saturated.