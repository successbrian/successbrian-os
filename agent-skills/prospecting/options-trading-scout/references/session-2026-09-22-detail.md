---
# Options Trading Scout - Session 2026-09-22 Detail

## Executive Summary
- **Net-new prospects: 4** (elopez592, doksha66666-arch, TonyWu20, Junya Nakazato)
- **Source: GitHub search/commits for yx_wang (OptionIncome founder)**
- **All social platforms remain blocked**: Reddit (403), Twitter (401), YouTube (429)
- **HN Firebase: 100% empty for options founders** — STOP checking
- **Clone collection: SATURATED** — all 5 fresh repo candidates were already in DB
- **GitHub API: 45/60 remaining** (reset: 1789914684)

## GitHub Search Queries (Verified Working)

### Repository Search -> Clone -> Git Log
All queries used compound terms for specificity. Results checked against full `people.emails` table for net-new.

| Query | Result | New Repos Found | Net-NEW After DB Check |
|-------|--------|-----------------|------------------------|
| `options+screener+trading+python` | 18 repos | philfoster/option_screener (49★) | 0 (already in DB) |
| `covered+call+automation` | 18 repos | kbrovibes/stonkbro (2★), SankarSrinivasan1/Options-Trading-Strategies (1★) | 0 (already in DB) |
| `wheel+strategy+options` | 111 repos | **alpacahq/options-wheel (133★)**, CryptoGnome/WheelForge (5★), chrischow/agamotto (2★), HaroonPashaaa/pasha-capital (4★), AlexLiu0130/ibkr-options-assistant (5★) | 0 (already in DB) |

**Key Insight**: The `alpacahq/options-wheel` (133★) repo is a NEW high-value target NOT in the existing clone collection. **Add to priority clone list for next cycle.**

### GitHub Commit Search (For HN Founders)
Used compound query to bypass HTTP 422 on pure `author:{username}` queries.

| HN Author | GitHub Search | Email Found | Name Resolution |
|-----------|--------------|-------------|-----------------|
| yx_wang | `author:yx_wang+language:python` | 4 new | email-derived (tony.w21@gmail.com) |
| tchantchov | repos/404, search/403 | 0 | — |
| albertgudl | repos/404, search/403 | 0 | — |
| hughes7370 | repos/404, search/403 | 0 | — |

## HN Firebase Validation (12 usernames checked)
Result: **100% empty** — all returned `about=null` and `email=''`
- jansonlau, tchantchov, yx_wang, optioneer, hughes7370, albertgudl, chad_strategic, Jellifin, elastic_church, brcmthrowaway, kposehn, kalimasala

**Action**: STOP checking HN Firebase for options founders. It is DEAD for this niche.

## HN Algolia Story Search (3 queries)
| Query | Hits | New Emails |
|-------|------|------------|
| options+trading | 1,443 | 0 (all existing) |
| covered+call | 430 | 0 (all existing) |
| wheel+strategy | 38 | 0 (all existing) |

**Action**: HN Algolia is also SATURATED for net-new prospects. Use only for historical reference or broad industry research.

## Database State (people_unified)
```
Before: 3,979 options-scout people, 171 emailless
After:  3,983 options-scout people, 171 emailless (unchanged)
Net-new: +4 prospects, all with verified emails
```

## Inserted Prospects
```sql
-- 1. Elopez User
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Elopez','User','options-scout','{options_trading}', 'new');
-- Email: elopez592@gmail.com

-- 2. Doksha Arch  
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Doksha','Arch','options-scout','{options_trading}', 'new');
-- Email: doksha66666@gmail.com

-- 3. Tony Wu
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Tony','Wu','options-scout','{options_trading}', 'new');
-- Email: tony.w21@gmail.com

-- 4. Junya Nakazato
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Junya','Nakazato','options-scout','{options_trading}', 'new');
-- Email: nakazato_junya@ca-adv.co.jp
```

## Next Cycle Recommendations
1. **Clone alpacahq/options-wheel FIRST** — 133★, not in existing collection, focuses on wheel strategy
2. **Check the 5 fresh repo candidates** (philfoster/option_screener, chrischow/agamotto, etc.) for new commits that may have appeared since last check
3. **Backfill 171 emailless records** — priority before seeking more prospects
4. **Monitor GitHub API** — wait for reset before running more searches
5. **Consider adjacent repos**: lumibot, nautechsystems/nautilus_trader, QuantPDE for diversification