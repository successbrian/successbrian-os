# Session 2026-08-28 — Dual-Window GitHub + Description-Prefilter

## Date: Aug 28, 2026
## Result: 18 net-new prospects (IDs 271249630–271249647)

---

## Key New Technique: GitHub API Description Pre-Filter (BEFORE Cloning)

**The breakthrough this session.** Rather than cloning all ~346 forex-term repos and then filtering, do a **GitHub API description check first**:

```
GET https://api.github.com/repos/{owner}/{repo}
→ response.description → regex forex/not-forex filter
→ Only clone if forex-related
```

**Why it matters:**
- Saved ~185 non-forex clones (Fibonacci math repos, board-game frameworks, security scanners, web-scraping repos)
- 725 total unique repos across windows → 346 forex-term repos → **161 after description filter** (dropped 185 before touching git)
- Clone step is the bottleneck — filtering BEFORE cloning is the right order of operations

**Implementation:** `forex_extract_v2.py` does this in Phase 1 with a `get_repo_description()` call + `is_forex_repo(name, desc)` regex check before `git clone`.

**Regex (keep):**
```
forex|fx|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|gold-bot|
eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|
smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx
```

**Regex (reject — strong negative):**
```
board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|
smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|
svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|
ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|
face-recog|object-detect|classifier|regression|cluster|microservice
```

---

## Windows Searched

### Window 1: TODAY (`created:>2026-08-27`)
28 terms searched. High-value terms this window:
- `forex`: 15 repos
- `gold`: 13 repos (mostly jewelry noise)
- `xauusd`: 7 repos
- `smc`: 7 repos
- `scalping`: 6 repos
- `forex-signal`: 2 repos
- Most compound/dead terms (pip, breakout, hedging, swing, ctrader, currency-trading) = 0 or noise

### Window 2: JUL 2025 (`created:2025-07-01..2025-07-31`)
28 terms searched. High-value terms this window:
- `forex`: 716 repos
- `xau`: 116 repos
- `scalper`: 113 repos
- `mt5`: 187 repos
- `mql5`: 59 repos
- `xauusd`: 53 repos
- `metatrader`: 65 repos
- `forex-signal`: 48 repos
- `expert-advisor`: 42 repos
- `mt4`: 44 repos
- `scalping`: 118 repos
- `eurusd`: 27 repos
- `prop-firm`: 13 repos
- `prop-challenge`: 12 repos
- `carry-trade`: 7 repos
- `usdjpy`: 5 repos
- `gbpusd`: 3 repos

**JUL 2025 window confirmed as productive** — 18 prospects came from both windows together.

---

## Full Pipeline Results

| Stage | Count |
|-------|-------|
| Total unique repos across both windows | 725 |
| After farm/spam/AI-model filter | 724 |
| After forex-term filter (forex/scalper/mt5/etc.) | 346 |
| After description pre-filter (forex-content check before clone) | **161** |
| Cloned | 120 (cap) |
| Personal emails extracted | ~40 |
| Net-new after email-dedup | **18** |
| Yield (net-new / forex-repo candidates) | **11%** |

---

## Prospects Inserted (18)

| ID | Name | Email | Repo | Signal |
|----|------|-------|------|--------|
| 271249630 | Solve It | solve.it2008@gmail.com | 41319/mt4-public | Mt4-public |
| 271249631 | Amal Jeev | amaljeev3739@gmail.com | Amaljeevs/MT5BasicRiskManager | Mt5 risk manager |
| 271249632 | Labuschagne Anton | labuschagne.anton7@gmail.com | AntonLabus/forex-analysis-pro | Forex analysis pro |
| 271249633 | Collins Joel | dada4ash@gmail.com | Ash-Cyber/Computer-Organization/Hedge_Funder | Hedge Funder |
| 271249634 | Christos Worldsports | christos.worldsports@gmail.com | Christosxav/forex-eurusd-prediction | EUR/USD prediction |
| 271249635 | La Diego | la.diego42@gmail.com | DiegoTx1/EURUSD | EUR/USD bot |
| 271249636 | Mbahkoe Pendekar | mbahkoe.pendekar@gmail.com | Fikri-Bitwyre/forex-trader-enhanced | Forex trader enhanced |
| 271249637 | Gkk Bharat | gkk.bharat@gmail.com | KishoreScripts/MstockAPI | India Mstock API |
| 271249638 | Ahmad Hafshejani | dissonancee@gmail.com | QComputer/mql4-signal-server | MQL4 signal server |
| 271249639 | Zeeshan Ahmad | ahmadzee26@gmail.com | Zeeshanahmad4/Forex-Gold-Auto-Trader | ⭐ Gold auto-trader |
| 271249640 | Anshul Chaudhary | anshul.chaudhary@hotmail.com | anshul-chaudhary/mt4-currentfloatingpnl | Mt4 floating P&L |
| 271249641 | Cahya Putri | cahyaratrilukitaputri@gmail.com | cacastudymarket/xauusd-analysis | ⭐ XAUUSD analysis |
| 271249642 | Arash Metalww | arash.metalww99@gmail.com | charon-iv5/forex-signal-bot | Forex signal bot |
| 271249643 | Clayton Prickett | clayton.a.prickett@gmail.com | clayandthepotter/ai-gold-scalper | ⭐ AI gold scalper |
| 271249644 | Dipin Thapa | dipin.thapa1@gmail.com | dipinthapa/scalping-bot-for-prop-firm | ⭐ Prop-firm scalping |
| 271249645 | Facundo Fernandez | facujallia@gmail.com | facundoallia/carry-trade-analyzer | ⭐ Carry-trade analyzer |
| 271249646 | Gamma Rinaldi | gammarinaldi@yahoo.com | gammarinaldi/mql5 | MQL5 repo |
| 271249647 | Hoang Nguyen | hoanganh22041996@gmail.com | hoanganhnguyen123/MT4 | Mt4 repo |

⭐ = gold/XAUUSD/specialized strategy (highest forex intent)

---

## YouTube Result: 0 New Emails

YouTube channel-description scrape returned **0 new emails** this cycle. 76 channel IDs scraped across 6 search terms, all contact-form-gated or generic inboxes. Tier 84 (Aug 25) found 8 prospects — but most forex educator emails are now either in the DB or behind sign-in-gated contact forms.

**YouTube remains viable** but only for the first pass through a fresh channel set. Re-scraping same channels yields nothing new.

---

## Reddit/Twitter: Confirmed Blocked

- **Reddit r/Forex:** JS-rendered beta shell, no data accessible → BLOCKED
- **Twitter/X:** 301 redirect to login wall → BLOCKED

---

## Pipeline Scripts

| Script | Purpose |
|--------|---------|
| `/tmp/forex_search.py` | GitHub search across N terms + 2 windows, saves JSON |
| `/tmp/forex_extract_v2.py` | **Description pre-filter → clone → extract → dedup → batch insert** |
| `/tmp/forex_insert.py` | Batch DO block insert from JSON |
| `/tmp/forex_youtube.py` | YouTube channel ID scrape + HTML email extraction |

These scripts live in `/tmp` (ephemeral). For durable use, copy into the skill's `scripts/` directory.

---

## Next Run Guidance

**Untapped monthly windows (in order):**
1. JUN 2025 (`created:2025-06-01..2025-06-30`)
2. MAY 2025 (`created:2025-05-01..2025-05-31`)
3. APR 2025 (`created:2025-04-01..2025-04-30`)
4. MAR 2025 (`created:2025-03-01..2025-03-31`)
5. FEB 2025 (`created:2025-02-01..2025-02-28`)
6. JAN 2025 (`created:2025-01-01..2025-01-31`)

**Always run the description pre-filter before cloning.** This is now the standard workflow.

**YouTube:** only re-scrape if there is a genuinely new set of channels (e.g., new search terms not yet tried).
