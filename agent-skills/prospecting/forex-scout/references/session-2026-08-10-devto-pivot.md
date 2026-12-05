# Session: Aug 10, 2026 — dev.to Pivot (Tier 27)

## Context

GitHub fresh search skipped entirely — Tier 26 saturation confirmed (92% overlap, 19% yield). Pivoted to dev.to #forex author discovery as recommended by the skill. Strategy: dev.to → browser (see JS-rendered social links) → GitHub clone (commit email extraction).

TradingView and ForexFactory were attempted but produced zero leads — all TradingView authors use handles without personal sites; ForexFactory web search returned empty.

## Yield Summary

| Source | Profiles Scanned | Productive | Yield |
|--------|-----------------|------------|-------|
| dev.to #forex search (3 query variants) | 25+ | 5 | ~20% |
| GitHub clone (commit extraction) | 6 clones | 5 emails | 83% |
| GitHub API (user lookup) | 8+ calls | — | — |

**Overall: 5 prospects (4 new, 1 existing). DB IDs 235237443–235237446.**

## Productive dev.to Profiles (NEW — not in prior catalog)

| dev.to Handle | Real Name | Email | GitHub | How Found |
|--------------|-----------|-------|--------|-----------|
| timevolt | Jayant Potdar | jayantpotdar2006@gmail.com | — | Email ON dev.to profile (no GitHub chain needed!) |
| akaichinga | Ichinga Samuel | ichingasamuel@gmail.com | Ichinga-Samuel | dev.to → GitHub clone (AIOMQL repo) |
| kartikmehta8 | Kartik Mehta | kartikmehta202@gmail.com | kartikmehta8 | dev.to → GitHub clone |
| ertugrulmutlu | Ertugrul Mutlu | ertugrulmutlu004@gmail.com | ertugrulmutlu | dev.to → GitHub clone (PromptLedger repo) |
| vital7777 / java2890 | Henrique Vital | henriquevital1000@hotmail.com | henriquevital00 | dev.to → GitHub search → clone |

### 🔑 Key Pattern: Email Directly on Profile (Highest Yield)

Jayant Potdar (timevolt) had his email (`jayantpotdar2006@gmail.com`) visible directly on his dev.to profile page — no GitHub chain needed. This is the best-case scenario:

- Email visible in the profile sidebar under "Email address"
- Real name as profile display name
- Personal website linked
- Location visible (Pune, India)

**Recommendation:** On every dev.to profile, check for visible email BEFORE going through the GitHub chain. Some users expose it directly.

### 🔑 Key Pattern: Dual dev.to Accounts

Henrique Vital had TWO dev.to accounts — `vital7777` (MT5 trading content) and `java2890` (general dev + MT5 Telegram bot). The second account was found through a different search query (`forex+mt5+python` vs `forex+trading+bot`). When a promising author is found, try additional search queries to discover their other accounts — one may have the email or social links the other doesn't.

### 🔑 GitHub Chain Yield: 83%

4 of 5 emails came from `dev.to → GitHub handle → clone repo → git log --format='%an <%ae>'`. This is now a proven, high-yield chain for dev.to authors who don't expose email directly.

### Already Captured (from prior tiers, found again in dev.to search)

| dev.to Handle | Name | Status |
|--------------|------|--------|
| ambalogun | Ademola Balogun | Already in DB (squrrel@180gig.com) |
| marc_piatkowski_72bbec150 | Marc Piatkowski | Already in DB (marc.ptk@gmail.com) |
| dennislwm | Dennis Lee | Already in DB (dennislwm@gmail.com) |
| imankarimi | Iman Karimi | Already in DB (imankarimi.mail@gmail.com) |

## Dry Holes from dev.to (NEW)

| dev.to Handle | Display Name | Reason |
|--------------|-------------|--------|
| robeid | Roger Obeid | Only contact@divulge.tech, no personal email, no public GitHub repos |
| pydevtop | PyDev | All 3 GitHub repos empty (no commits to extract) |
| henry_lin_3ac6363747f45b4 | Henry Lin | GitHub `henrylin99` has no public repos |
| trendrider | Gennady | Only first name, no email or personal site |
| lkto1m | 1kto1m | Handle only, no real name |
| tuplemint | tuplemint.com | Company/product account, not a person |
| currencypig | Currency Pig | Brand account ("CEO at Currency Pig") |
| mikeperp | — | 404 — profile deleted |
| annaliesetech | AnnalieseTech | Handle only, no real last name |
| tomasz_dobrowolski_35d32c | Tomasz Dobrowolski | No email/social links, content is options not forex |

## GitHub Clone Throttle

Hit the auth throttle at clone #5 (expected per skill's documented limit of 8). Mitigation: spaced clones 2+ seconds apart, which worked for all 5 successful extractions.

## Search Queries That Worked

| Query | New Profiles Found |
|-------|-------------------|
| `forex+trading+bot` (sorted by published) | timevolt, trendrider, lkto1m, kartikmehta8, tuplemint, mikeperp |
| `forex+mt5+python` | vital7777, java2890 (same person), akaichinga, pydevtop |
| `forex+mql5+ea+trading` | robeid, annaliesetech, tomasz_dobrowolski, abrownfox001, currencypig, ertugrulmutlu, henry_lin |

## TradingView Attempt

Navigated to `tradingview.com/markets/currencies/ideas/` — top 7 authors scanned: KABHI_TA_TRADING, heniitrading, Alpha_Structure05, HAMED_AZ, JoeChampion, MR_GOLD_12, XAUApex. ALL are handles without personal website links. Confirms skill's assessment: "Most TradingView authors use handles, not real names."
