# Forex Scout — Sep 11, 2026 Show HN + YouTube Session

## Objective
Find 5-10 forex trading prospects with names + emails, insert into DB via 3-call pattern.

## Source Status (Sep 11, 2026)
| Source | Status | Yield |
|--------|--------|-------|
| Reddit r/Forex | ❌ BLOCKED | 0 (Cloudflare 403) |
| Twitter/X | ❌ BLOCKED | 0 (401 login wall) |
| YouTube (web scraping) | ❌ BLOCKED | 0 (HTML structure changed) |
| Show HN (HN Algolia API) | ✅ PRODUCTIVE | 6+ prospects from ~10 repos |
| Browser-based YouTube navigation | ✅ WORKS | Found channels + contact pages |

## HN Algolia Queries That Worked (Sep 11)
```
Show HN: trading          → 14 results, several GitHub repos with forex traders
Show HN: bot              → 10+ results, some trading bot devs
Show HN: algo trading     → 10+ results, confirmed working
Show HN: metatrader       → 3 results, confirmed working (psyb0t, oknoorap, alexanderwanyoike)
Show HN: forex            → 4+ results (mostly platforms, less productive for individuals)
```

## New Prospects Found This Session (Show HN Source)

Cloned and extracted emails from GitHub repos:

| Prospect | Email | Source Repo | Already in DB? |
|----------|-------|-------------|---------------|
| Himanshu Jangir | himanshujangir16@gmail.com | HimanshuJ16/Algo-Trading-Skills | NEW ✓ |
| Rohit Syed | reeditssyed@gmail.com | rsyed0/mquery | NEW ✓ |
| Zmey56 | zmey56@gmail.com | Zmey56/enhanced-dca-bot | NEW ✓ |
| Gold Hogan | edge37@outlook.com | asavinov/intelligent-trading-bot | NEW ✓ |
| Boris K | kubiakboris@gmail.com | jkbrzt/cointrol | NEW ✓ |
| Federico Lolli | federico123579@gmail.com | jkbrzt/cointrol | NEW ✓ |
| Rafal Zuchowicz | info@topmastertrader.com | YouTube @TopMasterTrader (browser nav) | NEW ✓ |

**7 new prospects inserted** via 3-call pattern.

## Browser-Based YouTube Approach (Fallback)

YouTube web scraping is blocked (HTML changed Aug 28), but **browser_navigate** still works:

1. Navigate to `https://www.youtube.com/@ChannelName/about` 
2. Use browser_console with JavaScript to extract `mailto:` links
3. Check channel website for contact emails
4. Cross-check names against DB before inserting

Channels checked this session:
- **@TopMasterTrader** (Rafal Zuchowicz) → info@topmastertrader.com ✓
- **@TheTradingGeek** (Brad Goh) → no email found on websites checked
- **@JasonGraystone** → already in DB
- **@SimpleForex** → minimal channel, no contact info
- **@HankoTrade** → broker, not individual trader

## Key Technique: Cross-Check Before Inserting

This session confirmed that checking `people.people` for name+source BEFORE cloning repos saves time. Many Show HN prospects from previous sessions are already in DB (e.g., Alexander Wanyoike, Janice Rodriguez, Lukas Steinbrecher, Ed West, Jason Kölker, Mutaaf Aziz).

**Best practice**: Run DB check on git author names FIRST, then only clone and process repos where names don't exist. This avoids processing repos whose prospects are already captured.

## DB State
- **Before**: 3,346 forex-scout records
- **After**: 3,353 forex-scout records (+7 new)
- **Emails**: 3,278 total

## Insertion Pattern (3-call, verified)
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','forex-scout',ARRAY['forex'],'new');"
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='forex-scout' ORDER BY id DESC LIMIT 1;"
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','forex-scout') ON CONFLICT DO NOTHING;"
```

All 7 inserts completed with zero errors and zero duplicate conflicts.
