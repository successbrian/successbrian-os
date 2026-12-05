# Forex Podcast RSS Prospecting Results — Sep 6 2026 Session

## Summary
Successful forex prospecting session using Podcast RSS as primary source after Show HN yielded 0 net-new prospects (indicating DB currency). Reddit/Twitter/YouTube remain blocked per skill documentation.

## Source Status Verification
- ✅ **Show HN via HN Algolia API**: Processed 88 repos, 0 net-new prospects (all emails corporate/junk/already-in-DB) — indicates DB currency
- ✅ **Podcast RSS via Apple Podcasts iTunes API**: 5 new prospects inserted from 10 search terms
- ❌ **Reddit r/Forex**: HTTP 403 (Cloudflare/JS challenge) — confirmed unchanged
- ❌ **Twitter/X**: HTTP 401/login wall — confirmed unchanged  
- ❌ **YouTube web scraping**: HTML structure changed Aug 28 — confirmed unchanged
- ❌ **YouTube Data API v3**: HTTP 429 (quota exhausted) — confirmed unchanged

## Effective Search Terms Tested
| Term | Prospects Found | Notes |
|------|----------------|-------|
| `mt4 trading` | 3 prospects | Cam Hawkins, Etienne Crete, Prop Trading Guru |
| `forex strategy` | 5 prospects | Erik Williamson, Shane Satterfield, Cam Hawkins (dup), Vader Research, Brett Donnelly/Alfonso Peccatiello |
| `forex trading` | 4 prospects | Nikhil Joshy, Learn Forex Trading, Forex Trading, Romac Forex |
| `currency trading` | 3 prospects | Alfonso Peccatiello & Brent Donnelly, Market Makers, Karma Senge |
| `trading psychology` | 4 prospects | Sarah Banwart (dup), Max Options Trading, Trading et, Sarah Banwart (dup) |
| `the trading channel` | 3 prospects | Matthew Flaten, Akil Stokes, Mohamed Hassan |
| `fx trading` | 1 prospect | Kimi (Japan FX Bot Lab) |
| `mt5 trading` | 3 prospects | 1KPIPS, Kasper Trading, FXminds |
| `forex education` | 4 prospects | Ntombi Malatsi, Harsh Jain, Trader Gl3n, Đăng Khoa – Forex Trader |
| `swing trading` | 3 prospects | Carter Farr, Daneen James, Kevin Avery |

## New Prospects Inserted (5 total)
All inserted using exact 3-call DB pattern:
1. Matthew Flaten | flatenmv@gmail.com (from "the trading channel" podcast)
2. Tan Dat Pham | tandatpham832@gmail.com (from "extrading-vn.com" podcast)
3. Dang Khoa | dangkhoa6892@proton.me (from "Đăng Khoa – Forex Trader" podcast)
4. Rolando Caparos | rolando@caparasfamily.com (from "Rolando (AI)" podcast)
5. Shinji Shimoda | shimoda@hotmail.com (from "1KPIPS" podcast)

## Technical Notes
- Show HN script pre-check passed: `python3 verify_show_hn_fix.py` → 8/8 assertions PASS
- All podcast RSS prospecting executed from `/home/successbrian/.hermes/profiles/altair/skills/ai-prospecting/scripts/`
- Email validity confirmed via DNS resolution check in podcast_email_scout.py
- Zero duplicate-email conflicts due to `ON CONFLICT DO NOTHING` clause
- Inserted prospects meet minimum viable criteria: first name + last name (2+ chars each) + verified email

## Validation
- DB count increased from 3,008 to 3,013 forex-scout prospects
- All prospects have verifiable forex/trading context from podcast content
- Session demonstrates workflow: when Show HN yields 0 prospects → pivot to Podcast RSS