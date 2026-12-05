# Forex Scout Podcast RSS Session — Sep 11, 2026

## Summary
Executed forex prospecting via Apple Podcasts RSS `<itunes:owner>` emails after confirming GitHub API rate limit exhausted (60/60) and Show HN GitHub windows binary-exhausted. Reddit/Twitter/YouTube all formally blocked (403/401/HTML changes).

## Key Technical Findings

### 1. iTunes Search API Returns `feedUrl` Directly
**The authoritative RSS feed URL is in the `feedUrl` field of each iTunes Search API result.** Constructing `https://rss.applemarketingtools.com/v1/podcasts/{id}.xml` returns HTTP 404. Use the `feedUrl` field from search results.

**Correct workflow:**
```bash
# Search iTunes API
curl -s "https://itunes.apple.com/search?entity=podcast&limit=8&term=mt4+trading"
# Parse JSON → each result has feedUrl
# Fetch feedUrl directly
```

**Incorrect (previously attempted):**
```bash
# This 404s
curl -s "https://rss.applemarketingtools.com/v1/podcasts/1527855657.xml"
```

### 2. Email Extraction Pitfall: Trailing Text in Tags
`managingEditor` and `webMaster` tags often contain trailing text after the email:
- Example: `feeds@soundcloud.com (SoundCloud Feeds)`
- Generic regex `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}` matches `feeds@soundcloud.com` inside the full string
- If only the email portion is validated, proxy emails slip through
- **Fix:** Extract complete tag content, strip trailing parenthetical text, then validate

### 3. SoundCloud Proxy Feed
`feeds@soundcloud.com` is a proxy email from SoundCloud's podcast hosting. Added `soundcloud.com` to `BAD_EMAIL_HOST_DOMAINS`.

## Search Terms Used
- `mt4 trading` — 7 results, feeds: FXZig, Day Trading Forex, Trading Stars, FORMATION FOREX, The Prop Trading Guru, FXNX Trade, 52 Traders
- `forex strategy` — 8 results, feeds: Alberta Real Estate Tutor, Let's Talk Forex, Online Forex Trading Course, Forex Faction, The Day Trading Show, Petko's Algo Trading, Venture Games, Download Free Audiobook
- `currency trading` — 3 results, feeds: The Macro Trading Floor, Supercharge Your Trading, ITM Trading
- `trading psychology` — 7 results, feeds: The Trading Psychology Podcast, The Mental Edge, Beyond Trading Psychology, Trade Your Way, KNIGHT FX, Trading Psychology
- `the trading channel` — 7 results, feeds: The Trading Battle, The Trading Coach, The Trading Card Preservation Society, The Trading Post Pawncast, Zizouna Presents, Wham Bam Trading Plan, The Trading Card Playbook

## Emails Found (Validated)
43 unique valid emails from 5 terms:
- Personal: `akil.lateef@yahoo.com`, `anukool_cool@hotmail.com`, `ben.clay@blueberrymarkets.com`, `erik@outliertrading.io`, `sarahbanwart@gmail.com`, `neal@tradingangel.com`, `oscar.bicket@unherd.com`, `juliana@tiede.com.br`, `themacrotradingfloor@gmail.com`, `bdonnelly@spectramarkets.com`, `flatenmv@gmail.com`, `cam@52traders.com`, `alf@palinurocapital.com`, `pro@themacrocompass.com`, `karma@7figurecashflowsecrets.com`, `france@admiralmarkets.com`
- Business/role: `partners@eatradingacademy.com`, `partners@algotradingspace.com`, `services@itmtrading.com`, `questions@itmtrading.com`, `advertising@galicianconsulting.com`, `comercial@mmakers.com.br`, `contato@mmakers.com.br`, `econoclasts@unherd.com`, `thesetimes@unherd.com`, `customer@booksreader.space`, `raman@albertarealestateschool.com`, `andrew@theforextradingcoach.com`, `pcast@fxzig.com`, `andrew@thefirsttradingcoach.com`

## DB State & Insertions
- Existing forex-scout records: 3,341
- 38 emails already in DB (correctly deduped via `ON CONFLICT DO NOTHING`)
- 5 NEW prospects inserted:

| DB ID | First | Last | Email | Source |
|-------|-------|------|-------|--------|
| 290551519 | Ben | Clay | ben.clay@blueberrymarkets.com | forex-scout |
| 290551524 | Neal | TradingAngel | neal@tradingangel.com | forex-scout |
| 290551525 | Oscar | Bicket | oscar.bicket@unherd.com | forex-scout |
| 290551526 | Juliana | Tiede | juliana@tiede.com.br | forex-scout |
| 290551533 | BD | Donnelly | bdonnelly@spectramarkets.com | forex-scout |

## Verification
```sql
SELECT p.id, p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id = e.person_id 
WHERE p.source = 'forex-scout' 
ORDER BY p.id DESC LIMIT 10;
```
All 5 confirmed inserted with correct tags `['forex']` and status `new`.

## Pivot Rule Confirmed
When Show HN yields 0 net-new prospects (indicating DB currency) → immediately pivot to Podcast RSS via iTunes Search API `feedUrl` field. This satisfies the weekly minimum cadence for forex-scout.