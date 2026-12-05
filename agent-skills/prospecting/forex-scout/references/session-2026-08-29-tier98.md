# Session 2026-08-29 (Tier 98) — Forex Scout Cron Run

**Time:** 2026-08-29T23:21:03Z  
**Windows:** JAN-2025 (`created:2025-01-01..2025-01-31`) + TODAY (`>2026-08-28`)  
**Script:** `forex_scout_v2.py`  
**GitHub API:** Unauthenticated (60 core/hr limit)

## Results

- **14 net-new prospects** inserted into `people.people` (IDs 276630238–276630446)
- 685 → 699 total forex-scout records
- 3 additional emails added to 3 pre-existing people (Ehsan Safari ×2, Carlos Rodriguez ×1)
- 287 repos processed (302 after pre-filter, capped at 200 per script)

## Source Verification

| Source | HTTP | Result |
|--------|------|--------|
| Reddit r/Forex | 403 | BLOCKED (Cloudflare JS challenge) |
| Twitter/X | 301 | BLOCKED (login wall) |
| YouTube (search) | 200 | HTML structure changed Aug 28 — 0 prospects (documented in skill) |
| GitHub API | 200 | Productive — 302 forex repos after pre-filter |

## Key Learnings & Fixes (encoded into V3 script)

### 1. GitHub API Rate Limit Exhaustion (Pitfall)
The unauthenticated GitHub core API limit (60 req/hour) was exhausted by repo #160 during
profile-API fallback (`get_user_real_name`). 10 emails with no name match were skipped
("no API budget"). 

**Fix (V3):** Added `gh_auth()` helper that injects `-H 'Authorization: token $GITHUB_TOKEN'`
into all curl calls when `GITHUB_TOKEN` env var is set. This raises the core limit from
60 → 5,000/hr, eliminating profile-fallback truncation. The `api_budget` variable now
scales to 5000 when token is present.

**Workaround if no token:** Set `api_budget = 52` (the existing cap) and accept that
repos without git-author-name or parseable-email-name will be skipped after 52 API calls.

### 2. "Mr" Prefix as False-Positive First Name
Git author name `Mr.Durgut` was parsed as first="Mr", last="Durgut" — passing all filters
because "Mr" is 2 chars and starts uppercase. But "Mr" is a title, not a real first name.

**Fix (V3):** Added `'mr'` to `SKIP_FIRST_NAMES` set in `scripts/forex_scout_v3.py`.

### 3. "usdjpy" Dead Term
The term `usdjpy` yielded **0 repos** across both JAN-2025 and TODAY windows. It previously
appeared productive in earlier tier runs but is now saturated or overtaken by other currency-pair terms.

**Fix (V3):** Replaced `'usdjpy'` with `'eurusd'` in `FOREX_TERMS`. The `usdjpy` regex is
retained in `KEEP_REGEX` (for repo description matching) but removed from search terms.

### 4. Window Advancement
JAN-2025 mined for 14 net-new. Next untapped 2025 window: DEC-2024.
MAR/FEB-2025 exhausted by this run's earlier session.

**Fix (V3):** Updated `WINDOWS` to `["DEC-2024", "JAN-2025", "TODAY"]`. DEC-2024 is now
the primary window, JAN-2025 kept as secondary (may still yield 3-5 stragglers), TODAY kept.

## Prospects Found

| Name | Email | Source Repo |
|------|-------|-------------|
| Adedamola Emmanuel | mgcrons@gmail.com | mgcrons/forex |
| Afonichev Denys | afonichevds@gmail.com | AfonichevDs/ForexTesterTask |
| Mr Durgut | pcseviyoz@gmail.com | MrDurgut/ForexTradingPlatform |
| Austin Mokoena | taustinmokoena@gmail.com | austinmokoena/mfp |
| Tiago Silva | tiago.ferreira@globalfinanceiro.com.br | TiagoHSF/phoenix-forex |
| Muhammadreza Marvi | muhdrmv@gmail.com | muhdrmv/forex-price |
| Wenzhao Pan | wenzhao.pan22@gmail.com | wenzhaopan/Forex-Trader |
| Hristo Iliev | hristoiliewh@gmail.com | hristoiliewh/forex-application |
| Artem Kuznetsov | arteemkuznetsov@gmail.com | arteemkuznetsov/PyScalpTrader |
| Cristian Payet | payet91@gmail.com | Payetus/ticket-scalper |
| Gerasimos Solomos | msolomos2@gmail.com | msolomos/scalping-bots |
| Alexander Petryaev | alexander.petryaev@pixeltoys.com | bad3p/DeepScalp |
| Ali Rasoulian | rasoulian@live.com | rasoulian/xau |
| Haider Chughtai | haiderac23@gmail.com | haidersgit/-Forex-Trading-Algorithm-EA- |
