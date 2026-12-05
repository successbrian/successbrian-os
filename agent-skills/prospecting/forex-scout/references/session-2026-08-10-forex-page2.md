# Forex Scout Session — Aug 10, 2026 (forex topic page 2 + mql4 topic)

## Summary
- Strategy: Browser-scraped `github.com/topics/forex?page=2` for repos NOT in the 56-repo catalog
- Also checked `github.com/topics/mql4` for unique repos
- `forex-trading` and `algorithmic-trading` topic pages: 404 (don't exist)
- GitHub API: rate-limited (0/60) — used direct clone only
- 15 prospects found (DB IDs: 234972022–234972036)
- 8 repos tested, 7 yielded emails

## New Repos Discovered

### forex topic page 2 (sorted by stars)
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `JECSand/yahoofinancials` | 968 | Python | **6 prospects** (Alex McFarlane, Connor Sanders, Shaun Patterson, Sylvan Butler, Adriano Gigliuto, +1 handle skipped) |
| `Leo4815162342/dukascopy-node` | 843 | TypeScript | **3 prospects** (Damien Volatil, Leonid Pyrlya, Stuart Baumann) |
| `twelvedata/twelvedata-python` | 766 | Python | **3 prospects** (Jordan Bonilla, Egor Serikov, Simon Damberg) + 1 handle skipped (Ax_6) |
| `TickDB/tickdb-unified-realtime-marketdata-api` | 642 | Python | Org account only (dev@tickdb.ai) — skip |
| `Ameobea/tickgrinder` | 593 | Rust | **1 prospect** (Casey Primozic) |
| `debut-js/Indicators` | ? | TypeScript | **1 prospect** (Dmitriy Yurov) + 1 first-name-only skipped |

### mql4 topic page
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `matthewkastor/Metatrader` | 161 | HTML | **1 prospect** (Matthew Kastor) |
| All others on page | various | various | Already in catalog (EA31337, vdemydiuk, EarnForex, peterthomet, harveybc, etc.) |

### Additional — forex topic page 1
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `ta4j/ta4j` | 2,500 | Java | **1 prospect** (David Pang) |

## Prospects Inserted (15 total)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 234972022 | David Pang | davidzhe@gmail.com | ta4j/ta4j |
| 234972023 | Alex McFarlane | alexander.mcfarlane@physics.org | JECSand/yahoofinancials |
| 234972024 | Connor Sanders | conned121@gmail.com, jecsand@pm.me | JECSand/yahoofinancials |
| 234972025 | Shaun Patterson | shaunpatterson@gmail.com | JECSand/yahoofinancials |
| 234972026 | Sylvan Butler | gitstuff.sylvan@xoxy.net | JECSand/yahoofinancials |
| 234972027 | Damien Volatil | volatil.capital@gmail.com | Leo4815162342/dukascopy-node |
| 234972028 | Leonid Pyrlya | leonid.pyrlya@gmail.com | Leo4815162342/dukascopy-node |
| 234972029 | Stuart Baumann | stuart@stuartbaumann.com | Leo4815162342/dukascopy-node |
| 234972030 | Jordan Bonilla | jbonilla@taoshi.io | twelvedata/twelvedata-python |
| 234972031 | Egor Serikov | serikov.egor@gmail.com | twelvedata/twelvedata-python |
| 234972032 | Simon Damberg | damberg.simon00@gmail.com | twelvedata/twelvedata-python |
| 234972033 | Dmitriy Yurov | narkozzforb@gmail.com | debut-js/Indicators |
| 234972034 | Casey Primozic | me@ameo.link | Ameobea/tickgrinder |
| 234972035 | Matthew Kastor | matthewkastor@gmail.com | matthewkastor/Metatrader |
| 234972036 | Adriano Gigliuto | adrianogigliuto@yahoo.it | JECSand/yahoofinancials |

## Key Insights

1. **forex topic page 2 (repos #21-40) was productive** — 7 new repos, 6 yielded emails. Stars dropped from 25K→968 range. Quality still good.
2. **forex page 2 repos were all completely new** — zero overlap with the existing 56-repo catalog. The 1916-repo forex topic is far from exhausted.
3. **dukascopy-node was the most forex-specific find** — Damien Volatil's email domain (volatil.capital) screams forex trader. 3 solid leads.
4. **yahoofinancials was a surprise high-yield** — 6 emails from a financial data repo. Adjacent to forex but still relevant.
5. **mql4 topic page had almost nothing new** — 354 repos, but the top 10 are almost all already in the catalog from mql5/metatrader5/forex topics.
6. **Total forex-scout: 158 people, 161 emails** — growing steadily.

## Next Cycle Strategy
- `github.com/topics/forex?page=3` — page 3 will have repos #41-60, stars likely 300-500 range
- Could also try `github.com/topics/metatrader4` if it exists
- Deeper depth (100) on ta4j/ta4j — only got 1 email at depth 50, but it has 2.5k stars and likely many more contributors
