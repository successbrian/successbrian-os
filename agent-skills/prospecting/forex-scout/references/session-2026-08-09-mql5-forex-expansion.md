# Forex Scout Session — Aug 9, 2026 (MQL5 + Forex Topic Expansion)

## Summary
- Strategy: Browser-scraped `github.com/topics/mql5` (627 repos) + `github.com/topics/forex` (1916 repos) for fresh repos NOT in the 47-repo catalog
- 14 new prospects found (DB IDs: 234971319–234971332)
- 18 repos tested, 9 yielded emails
- GitHub API: rate limited (0/60 — used direct clone only)

## New Repos Discovered

### mql5 Topic (627 repos — many overlap with metatrader5)
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `EA31337/EA31337` | 1,304 | C++ | **2 prospects** (Adrian Kierzkowski, Marco Chan) |
| `EarnForex/PositionSizer` | 584 | MQL5 | Business emails only (contact@earnforex.com) — skip |
| `peterthomet/MetaTrader-5-and-4-Tools` | 458 | MQL5 | "Peter" only, generic info@ email — skip |
| `MegaJoctan/MALE5` | 266 | MQL5 | **1 prospect** (Omega Joctan — ML for MQL5!) |
| `yulz008/GOLD_ORB` | 264 | MQL5 | Empty clone — no git history |
| `EA31337/EA31337-classes` | 261 | MQL5 | Duplicate of EA31337 (same author) |
| `EA31337/EA31337-Libre` | ? | MQL5 | Empty clone |
| `EarnForex/MarketProfile` | ? | MQL5 | Handles only (BRMateus2, prabs80) — skip |

### metatrader5 Topic (deeper scroll, beyond first ~20)
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `AbdulWasay13/TradingView-Pipe-Executor` | ? | ? | Empty clone |
| `Dream-XR/MT5-Post-Trade-Insight-Reporter` | ? | ? | Empty clone |
| `Nguyen-Phu-Cuong/Matrix-Confluence-Scorer` | ? | ? | **1 prospect** (Nguyen Phu Cuong) |
| `dbgucci1017/MT5-Equity-Guardian-Trailing-Pro` | ? | ? | Empty clone |
| `Syed-Imran88/MT5-Exposure-Mesh-Analyzer` | ? | ? | Empty clone |
| `mobilesitebytim/Forex-Trend-Dashboard-Engine` | ? | ? | Empty clone |

### forex Topic (1916 repos — many overlap with existing catalog)
| Repo | Stars | Language | Status |
|------|-------|----------|--------|
| `nautechsystems/nautilus_trader` | 25,346 | Rust | **1 prospect** (Chris Sellers) — Rust-native trading engine |
| `QuantConnect/Lean` | 21,123 | C# | **1 prospect** (Martin Molinero) — algo trading engine; 2 existing (Jhonathan Abreu, Kobi Hikri from options-scout) |
| `NoFxAiOS/nofx` | 12,675 | Go | Org account only (tinklefund) — skip |
| `StockSharp/StockSharp` | 10,463 | C# | Business email only (mika@stocksharp.com) — skip |
| `fawazahmed0/exchange-api` | 2,456 | Python | **1 prospect** (Fawaz Ahmed) — currency exchange API |
| `lineofflight/frankfurter` | ? | Ruby | **1 prospect** (Hakan Ensari) — currency exchange API |
| `lit26/finvizfinance` | ? | Python | **6 prospects** (Adam Muzzarelli, Bode Oyeneye, Huzaifa Zahoor, Larry Bowden, Tianning Li, Lucas Lofaro) — finviz scraper |
| `florianv/swap` | ? | PHP | Many contributors but currency formatting library, not forex-specific — skipped for quality |
| `facioquo/stock-indicators-dotnet` | ? | C# | Empty clone |

## Prospects Inserted (14 total)

### Tier A — Forex-Specific (8)
| ID | Name | Email | Repo |
|----|------|-------|------|
| 234971319 | Adrian Kierzkowski | adrian.kierzkowski@gmail.com | EA31337/EA31337 |
| 234971320 | Marco Chan | marcochan94@hotmail.com | EA31337/EA31337 |
| 234971321 | Omega Joctan | omegajoctan@gmail.com | MegaJoctan/MALE5 |
| 234971322 | Nguyen Phu Cuong | cuongnguyenphu2206@gmail.com | Nguyen-Phu-Cuong/Matrix-Confluence-Scorer |
| 234971323 | Fawaz Ahmed | fawazahmed0@hotmail.com | fawazahmed0/exchange-api |
| 234971324 | Hakan Ensari | hakanensari@gmail.com (+ me@hakanensari.com) | lineofflight/frankfurter |
| 234971325 | Martin Molinero | martin.molinero1@gmail.com | QuantConnect/Lean |
| 234971326 | Chris Sellers | chris@cjdsellers.io | nautechsystems/nautilus_trader |

### Tier B — Financial Data (6)
| ID | Name | Email | Repo |
|----|------|-------|------|
| 234971327 | Adam Muzzarelli | admuzzarelli@gmail.com | lit26/finvizfinance |
| 234971328 | Bode Oyeneye | o.oyeneye1@gmail.com | lit26/finvizfinance |
| 234971329 | Huzaifa Zahoor | huzaifazahoor654@gmail.com | lit26/finvizfinance |
| 234971330 | Larry Bowden | shuttleboy24@yahoo.com | lit26/finvizfinance |
| 234971331 | Tianning Li | ltianningli@gmail.com | lit26/finvizfinance |
| 234971332 | Lucas Lofaro | lucasmlofaro@gmail.com | lit26/finvizfinance |

## Pre-existing (deduped)
| Name | Email | Source |
|------|-------|--------|
| Pratyush Shukla | ps4534@nyu.edu | ai-scout |
| Jhonathan Abreu | jdabreu25@gmail.com | options-scout |
| Kobi Hikri | kobi.hikri@gmail.com | options-scout |

## Key Insights

1. **mql5 topic heavily overlaps with metatrader5** — most top repos are the same. The unique repos (EA31337, MALE5, GOLD_ORB) were productive.
2. **forex topic is huge (1916 repos)** but many are duplicates from the existing 47-repo catalog. The unique high-value repos (nautilus_trader, QuantConnect/Lean, exchange-api, finvizfinance) were productive.
3. **Empty clones are rampant** — 9 of 18 repos cloned had zero git history. These are template repos or documentation-only.
4. **Low-star repos on topic pages are almost always empty** — skip repos < 100 stars from topic pages unless they have recent activity.
5. **167 total forex-scout records** — growing steadily. The reservoir of forex repos on GitHub is large (1916 forex + 627 mql5 + 543 metatrader5), but quality decreases rapidly below the top ~50-100 repos.

## Next Cycle Strategy
- `github.com/topics/mql4` — separate topic, different repos
- `github.com/topics/forex-trading` — more specific topic
- `github.com/topics/algorithmic-trading` — broader but forex-adjacent
- Deeper scroll on mql5 and forex topic pages (only ~25 of 627 mql5 repos examined)
- Consider `florianv/swap` contributors if quality bar is lowered
