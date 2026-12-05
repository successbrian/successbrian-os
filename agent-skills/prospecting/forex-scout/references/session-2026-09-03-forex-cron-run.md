# Forex Scout — Sep 3 2026 Run

## Window Status: 2018 Exhausted

GitHub monthly windows **MAR-2018 + FEB-2018** fully exhausted:
- 39 repos processed (all 13 targeted terms)
- 0 new prospects
- Confirming binary exhaustion signal: ~2.7% yield on MAR/FEB-2018 (1-2 clean from 37 repos in Sep 2 Run 7)
- 2018 GitHub window supply is **DEPLETED** — do not revisit

## Show HN Fallback — This Run

Switched to Show HN via HN Algolia API as fallback source. Workflow:
1. Query HN Algolia API for forex/trading Show HN posts
2. Extract GitHub repo URLs from results
3. Clone with `--filter=blob:none --no-checkout`
4. Extract commit emails via `git log --all --format='%an|%ae' --no-merges`
5. Apply standard forex-scout filters (is_junk_email, infer_name, name/email mismatch)

### Sep 3 Results: 6 prospects from ~6 repos

| Repo | Term | Prospects |
|------|------|-----------|
| alexanderwanyoike/the0 | Show HN: forex | Alexander Wanyoike (alex.m.wanyoike@gmail.com), Janice Rodriguez (jrodriguez300@gmail.com) |
| lukstei/trading-backtest | Show HN: algo trading | Lukas Steinbrecher (lukas@lukstei.com) |
| edtechre/pybroker | Show HN: algo trading | Ed West (edtechre@gmail.com), Jason Kölker (jason@koelker.net) |
| mutaaf/MarketDigest | Show HN: forex | Mutaaf Aziz (mutaafaziz@gmail.com) |
| psyb0t/mt5-httpapi | Show HN: metatrader | Ciprian Mandache (psyb0t@51k.eu) — private domain; Marin Stoyanov (stoyanovmarin@gmail.com) — trading domain |
| oknoorap/aurum79 | Show HN: metatrader | Ribhararnus Pracutian (oknoorap@gmail.com) |

**Note:** Some repos had emails from non-forex domains (e.g. 51k.eu personal domain, algotradingspace.com trading blog, 163.com Chinese email). Applied standard forex filters — only forex-specific devs inserted.

**QQ email spam caught:** `shanliuling|1362913430@qq.com` from the0 — numeric-only local part caught by `^[0-9]{5,}@qq.com$` junk pattern.

## Show HN Query Effectiveness (Sep 3 findings)

| Query | GitHub repos found | Forex relevance |
|-------|-------------------|-----------------|
| `Show HN: forex` | forexbook.com, forexneuron.com, ifxhub.com, forex.gg | Mixed (platforms, not devs) |
| `Show HN: metatrader` | psyndicate, oknoorap/aurum79, alexanderwanyoike/the0 | ✅ Good — real EA/bot devs |
| `Show HN: forex bot` | oryntrade.com, finestel.com, tordess.com | Platforms, not devs |
| `Show HN: algo trading` | lukstei/trading-backtest, edtechre/pybroker, gunbot-quant | ✅ Good — real trading devs |
| `Show HN: trading strategy github` | pybroker, trading-backtest, gunbot-quant, kronos, flox | ✅ Good — algotrading devs |
| `Show HN: gold trading` | pricedingoldelite.com, zero-was-here/tradingbot (AI) | ❌ Not forex-specific |
| `Show HN: xauusd` | 0 results | ❌ |
| `Show HN: scalping` | Scalping ticketing systems (wrong domain) | ❌ |
| `Show HN: fx` | fxradar.live, crowdsfx.com | Platforms, not devs |
| `Show HN: forex github` | celestialdb (React), mutaaf/MarketDigest | ✅ mutaaf is good |
| `Show HN: forex github mt4` | MPL (Pine Script DSL) — not forex-specific | ⚠️ Marginal |

**Best Show HN queries for forex devs:** `Show HN: metatrader`, `Show HN: algo trading`, `Show HN: trading strategy github`, `Show HN: forex` (filter for GitHub URLs only)

## Key Technical Notes

- **HN Algolia API:** `https://hn.algolia.com/api/v1/search?query=Show%20HN%3A%20{term}&tags=story&hitsPerPage=30`
- **Private repo clone failure:** Some Show HN repos are private or require auth — `fatal: could not read Username` = skip
- **Corporate/brand leads to skip:** `forexbook.com` (platform), `forexneuron.com` (AI signals startup), `oryntrade.com` (no-code platform) — these are companies, not individual traders
- **Verified Show HN → GitHub repos this session:** 6 repos cloned, 6 yielded ≥1 clean prospect

## Action Items

1. **Update WINDOWS in forex_scout_v4.py** — remove MAR/FEB-2018, advance to next era (Show HN is now the primary source for fresh forex devs)
2. **Consider automating Show HN search** in `forex_scout_v4.py` — add `show_hn_search()` function that queries HN Algolia API, extracts GitHub URLs, and processes them through the existing clone/extract pipeline
3. **2018 windows are dead** — next steps: Show HN (primary), then consider MQL5.com developer profiles, or forex Reddit (if Cloudflare bypass found)
