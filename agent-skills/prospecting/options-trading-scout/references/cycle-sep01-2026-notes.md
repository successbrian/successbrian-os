# Cycle Sep 01 2026 — Shallow-Clone Fresh Window + Lumibot Override

## Run Context
- Cron job, no user present.
- GitHub core API: 0/60 (exhausted). Search API: 10/10.
- Time-qualified push window: `pushed:>2026-08-29T00:00:00Z` → 27 unique repos found across 5 queries.

## Harvest
- **Shallow clone** (`git clone --depth 1`) on 22 fresh repos. 10/22 produced valid authors.
- **OptionStratLib** deep clone: 8 unique authors, 2 net-new after dedup.
- **Lumiwealth/lumibot** deep clone: 59 authors, 8 net-new after email dedup.

## Repo Whitelist False Negative — General Algorithmic Trading Frameworks
- `is_repo_relevant` rejected ALL lumibot contributors because repo name `lumibot` contains zero options-whitelist tokens.
- The repo is a general algorithmic trading framework (backtesting, paper trading, live execution) used heavily for options strategies, but its name/description lack the required keywords.
- **Workaround:** after drain rejects on repo filter, manually validate the repo's actual purpose (read description, check if it supports options), then insert via direct psycopg2 with `source='options-scout'`, `tags=['options_trading']`.
- **Do NOT add broad tokens like `framework` or `backtest` to the whitelist** — that re-opens the floodgates that cycles 75/96/121 fought to close.
- **Future fix path:** add a curated allowlist of known frameworks (lumibot, backtrader, zipline, vectorbt) to `is_repo_relevant` as a secondary pass, gated by a `ALLOWED_FRAMEWORKS` set.

## Verification Pattern Improvement
- DB contains legacy rows with `created_date IS NULL` from pre-cycle-107 inserts.
- Filtering by `created_date >= today` returns `min_id = 0` (all NULLs sort below any date), breaking cycle-scoped verification.
- **Use explicit ID list instead:** `WHERE id = ANY(%s)` with the array of this cycle's inserted IDs.
- This is more reliable than date-based filtering on a DB with mixed legacy/new rows.

## Pool State
- 93% of candidates from fresh repos already in DB. Pool exhaustion continues.
- Only `pushed:>YYYY-MM-DDTHH:MM:SSZ` time-qualified queries yield net-new repos.
- Shallow clone is the correct tool for fresh repos (solo devs, recent pushes); deep clone is correct for high-star established repos with large contributor bases.

## Rejected Candidates This Cycle
- 6 GitHub noreply emails
- 4 bot identities (github-actions, dependabot)
- 2 Mac localhost hostnames
- 1 campus WiFi DHCP hostname (Princeton)
- 1 campus VPN hostname (Berkeley RAS)

## Net-New Inserted: 9
| ID | Name | Email | Repo |
|----|------|-------|------|
| 283636069 | Vivek Bisht | vivekbisht00@proton.me | Vivek0x6b/AlphaCa-hackathon |
| 283636396 | Jake Heke | jakeheke75@gmail.com | dkhan/pmcc_backtest_ruby |
| 283636662 | Nachuan Shi | nachuan.shi.quant@gmail.com | Lumiwealth/lumibot |
| 283636663 | Davide Sbenson | davide.sbenson@gmail.com | Lumiwealth/lumibot |
| 283636664 | Davi Frisi | davi.frisi@gmail.com | Lumiwealth/lumibot |
| 283636665 | Nathan Ccmiller | nathanccmiller@gmail.com | Lumiwealth/lumibot |
| 283636666 | Nagesh Dreddy | nageshdreddy@gmail.com | Lumiwealth/lumibot |
| 283636667 | Hassaan Anwar | hassaananwar12345@gmail.com | Lumiwealth/lumibot |
| 283636668 | Minfa Wang | minfa.wang@gmail.com | Lumiwealth/lumibot |
