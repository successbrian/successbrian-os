# Session 2026-09-19: Options Scout HN + GitHub Pipeline Results

## Context
Options trading prospecting cycle. All social platforms confirmed dead. HN + GitHub was sole viable method.

## Platform Status (Verified Sep 19 2026)
| Platform | Status | Detail |
|----------|--------|--------|
| Reddit (r/options, r/thetagang) | ❌ DEAD | 403 IP-blocked |
| Twitter/X | ❌ DEAD | 401 no bearer token |
| YouTube | ❌ DEAD | About pages JS-walled, Data API 0 leads |
| Web search | ❌ DEAD | Options queries return Investopedia/Wikipedia only |
| HN Algolia | ✅ WORKING | 48 options Show HN stories found |
| GitHub commit email | ✅ WORKING | Primary method |
| GitHub API | ⚠️ RATE LIMITED | 0/60 core, 0/60 code_search at peak |

## HN Algolia Results
- Query: "show hn" options compound terms → 48 unique HN authors
- HN about-field email yield: **0%** (48/48 had no discoverable email in about field)
- HN→GitHub handle mapping: **404** for 11+ authors (no GitHub account): bern4444, codenameaustin, sexy_year, westonplatter0, spartanJ, jaysonramirez, nileshkumar, shubham0501, hustleandkill, pierrecdn, khang
- HN→GitHub commit email: **2 net-new** from remaining authors

## GitHub Results
- 31 repos searched via API, 9 big repos cloned (lumibot 2075★, optopsy 1478★, vollib 1022★, fypy 147★, etc.)
- **All repos 95%+ DB hit rate** — repo bank fully exhausted for options trading
- Only 2 net-new candidates from all sources

## DB State
- Before: ~3,898 options-scout people
- After: ~3,940 options-scout people (net-new inserts only)
- 548 still new/un-enriched

## Key Findings
1. Options trading repo bank is fully saturated — big repos yield 0 net-new
2. HN about-field is 0% yield at current scale for options niche
3. Many HN Show HN authors have NO GitHub account (404, not rate limit)
4. HN→GitHub mapping broken for non-technical HN founders
5. Only strategy left: website scraping or completely new sourcing methods
