# Session 2026-08-08 — Cron Run: Fresh GitHub Search

## Method
GitHub Search API for repos with `created:>2026-02-01` — a fresh discovery approach when topic page pagination is exhausted.

## Repos Tested (8 total, 4 productive)

### Productive
| Repo | Stars | Emails |
|------|-------|--------|
| `JesusRS1/stock-trade-finance-api` | 139 | 3 (Matteo Antoci, Phui Hock, JesusRS1) |
| `dylanpersonguy/OpenCharts` | 30 | 1 (Dylan Person) |
| `victorwscwalker5297/apex-automated-ea` | 36 | 1 (Victor Walker) |
| `hallmichaelaogg3171/apex-ea-stop-loss` | 24 | 1 (Michael Hall) |

### Dry Holes
| Repo | Stars | Reason |
|------|-------|--------|
| `TraderAlice/OpenAlice` | 6,453 | Org account, no personal commits |
| `l3lackcurtains/trading-ops` | 49 | Empty (no commits) |
| `Paparusi/Clawtrade` | 30 | test@example.com only |
| `NulvexN/Forex-Scalping-EA-MT5-MT1` | 20 | Handle-only name, rambler.ru email |

## Prospects Inserted
| DB ID | Name | Email | Source Repo |
|-------|------|-------|-------------|
| 234988500 | Matteo Antoci | matteo.antoci@gmail.com | JesusRS1/stock-trade-finance-api |
| 234988501 | Dylan Person | dylanpersonguy@gmail.com | dylanpersonguy/OpenCharts |
| 234988502 | Victor Walker | wmsnlsngvl705@hotmail.com | victorwscwalker5297/apex-automated-ea |
| 234988503 | Michael Hall | oxmpnylho2005@hotmail.com | hallmichaelaogg3171/apex-ea-stop-loss |
| 234988504 | Phui Hock | phuihock@gmail.com | JesusRS1/stock-trade-finance-api |

## dev.to Scan
Scanned 6 forex authors via browser — 0 emails found:
- **Austin Oketch** — real name, 5 posts including XAUUSD tracker. GitHub `AustinoKe` has 0 repos. No contact info.
- **Iman Karimi** — real name, CNN forex article. GitHub `imankarimi` has Medium link but no email.
- **Shridhar G Vatharkar** — 43 posts, prolific forex content. Content marketer (TraderMade API promoter). Skip.
- **Emily** (emily19980210) — first name only, forex WebSocket articles. No contact info.
- **Matthieu David** — real name, backtesting engine builder. 3 posts, no external links. No contact info.
- **kalos** (kalos889) — handle only, low-signal.

## New Learnings
1. **Fresh search viable**: GitHub Search API for recent repos is a legitimate discovery channel when topic pages are exhausted. Yield rate ~50% (4/8 productive).
2. **git clone auth throttle**: After ~5-8 shallow clones in quick succession, GitHub returns auth prompts even for public repos. Cap at 8 per session, space 2+ seconds apart.
3. **Low-star repos can deliver**: Stars 24-139 range yielded real prospects with diverse signals — from EA developers to open-source TradingView alternatives.
4. **dev.to yield declining**: 6 profiles, 0 emails this run. The well of forex dev.to authors with visible emails may be dry.
