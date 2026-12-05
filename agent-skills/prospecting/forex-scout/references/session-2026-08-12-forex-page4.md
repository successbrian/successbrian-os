# Forex Scout Session — Aug 12, 2026 (forex page 4 + mt5 topic)

## Summary
- Strategy: Browser-scraped `github.com/topics/forex?page=4` and `github.com/topics/mt5` for uncataloged repos
- `github.com/topics/forex-trading-bot` → 404, topic does not exist
- 10 repos tested (6 from page 4, 1 from mt5, 3 additional page 4)
- 4 new prospects found from 4 productive repos
- DB IDs: 234984112–234984115
- 74 repos cataloged (70 prior + 4 new productive)

## Repos Tested

### Productive
| Repo | Stars | Language | Yield | Notes |
|------|-------|----------|-------|-------|
| `rapmd73/JackrabbitRelay` | 120 | Python | 1 email | Rose Heart, sole dev, active |
| `WojciechZankowski/iextrading4j` | 123 | Java | 1 email | Wojciech Zankowski, sole dev |
| `crazzyghost/alphavantage-java` | 100 | Java | 1 email | Sylvester Sefa-Yeboah (2 git configs merged) |
| `Hainrixz/maia-skill` | 127 | TypeScript | 1 email | Enrique Henry, Claude Code skill for multi-agent trading |

### Dry Holes
| Repo | Stars | Reason |
|------|-------|--------|
| `zeta-zetra/chart_patterns` | 112 | "Info Zetra" — company name, not a person. Email: info@zetra.io |
| `Roffild/RoffildLibrary` | 120 | "Roffild" — single name/handle only. Email: roffild@gmail.com |
| `Cursivez/journalit` | 202 | All commits from `users.noreply.github.com`. Handle "Cursivez" only. |
| `Yumerain/EA-MQL4` | 149 | Handles only: "crispyrice", "Yumerain". Chinese email providers (@163.com). |
| `9nix6/Median-and-Turbo-Renko-indicator-bundle` | 101 | "Artur" — first name only, no surname. Deep fetch to 50 confirmed. |
| `Aloni-zin/Equity-Ray-Tracer` | 151 | HTML-only, empty clone (no commits). |
| `tharindu2028/Trade-Terminator-Closer` | 151 | HTML-only, empty clone (no commits). |

### Already Cataloged on Page 4 (skipped)
| Repo | Stars | Reason |
|------|-------|--------|
| `3aLaee/xauusd-trading-bot` | 141 | Tier 5 — single-char name |
| `IDouble/Forex-USD-Currency-Market-Chart` | 134 | Same owner as Tier 9 IDouble/Market-Overview (Alpay Yildirim already captured) |
| `EA31337/EA-Tester` | 131 | Same author as EA31337 (Tier 7, captured) |
| `Signal-Execution-Labs/forex-trading-ai-agent` | 124 | Org account |
| `ejtraderLabs/ejtraderMT` | 118 | Org account (captured in Tier 6) |
| `Real-time-finance/finance-websocket-API` | 117 | Org account |
| `EA31337/EA31337-strategies` | 111 | Same author as EA31337 (Tier 7, captured) |
| `hootnot/saxo_openapi` | 107 | Same author as Tier 1 hootnot/oanda-api-v20 |
| `hootnot/oandapyV20-examples` | 154 | Same author as Tier 1 hootnot |
| `barchart/barchart-ondemand-client-python` | 106 | Org account (barchart is a financial data company) |

### Already Cataloged on MT5 Page 1 (skipped)
All 20 repos on mt5 page 1 were already in catalog except `Cursivez/journalit` (tested above).

## Prospects Inserted (4 people, 4 emails)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 234984112 | Rose Heart | rapmd73@gmail.com | rapmd73/JackrabbitRelay |
| 234984113 | Wojciech Zankowski | info@zankowski.pl | WojciechZankowski/iextrading4j |
| 234984114 | Sylvester Sefa-Yeboah | smsefayeboah@gmail.com | crazzyghost/alphavantage-java |
| 234984115 | Enrique Henry | enriqueers98@gmail.com | Hainrixz/maia-skill |

## Key Insights

1. **Page 4 yield cratered** — 4 prospects from 10 repos tested vs 9 from 8 on page 3. Page 4 repos are 100-154★ range, mostly HTML shells, single-contributor, and handle-only names.
2. **HTML dominance on page 4** — 6 of 20 repos on page 4 were HTML-only shells (used as landing pages, not real code repos). Zero commits = zero emails.
3. **MT5 topic saturation** — Every repo on mt5 page 1 was already cataloged from forex/metatrader5/mql5 topics. Topic overlap is ~100%.
4. **`forex-trading-bot` topic does not exist** — 404. No alternate topic name.
5. **74 repos cataloged** — approaching genuine exhaustion of the forex GitHub ecosystem.
6. **Hainrixz/maia-skill** is notable — Claude Code AI agent skill for multi-agent trading analysis. Enrique Henry may be worth cross-pollinating as an AI/trading hybrid lead.

## Next Cycle Strategy
- `github.com/topics/forex?page=5` — expected to be nearly 100% dry (stars <100, all HTML/single-contributor)
- Cross-scout: several of these developers (Sylvester, Wojciech, Enrique) may appear in adjacent niches (Java fintech, TypeScript/Claude Code, crypto)
- Consider declaring forex GitHub mining at diminishing returns and pivoting to alternate sources (forexfactory forums, TradingView authors)
