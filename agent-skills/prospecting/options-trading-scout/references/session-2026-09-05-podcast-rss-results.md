# Options Trading Scout - Podcast RSS Results Session 2026-09-05

## Summary
Confirmed podcast RSS fallback approach works for options trading prospecting as of Sep 5 2026.
Found 4 new prospects with personal emails not previously in DB.

## Methodology
1. iTunes Search API queries for:
   - "options strategy"
   - "wheel strategy" 
   - "thetagang"
   - "0dte options"
   - "gamma exposure"
2. Fetched RSS feeds from top results
3. Parsed XML for:
   - Channel-level: `<itunes:owner><itunes:email>` and `<itunes:owner><itunes:name>`
   - Fallback: `<managingEditor>` or `<author>` fields
   - Episode-level: Scanned `<description>` for emails
4. Filtered emails against blocked domains and generic roles
5. Verified against existing DB to avoid duplicates

## Blocked Domains Used
Platform/CDN/generic domains that don't yield personal outreach:
- tastylive.com, optionalpha.com, libsyn.com, buzzsprout.com
- anchor.fm, captivate.fm, megaphone.fm, podbean.com, rss.com
- soundon.fm, simplecast.com, omnycontent.com, redcircle.com
- pdrl.fm, feed.podbean.com, feeds.captivate.fm, feeds.megaphone.fm
- rss.libsyn.com, radionetwork.libsyn.com, feeds.soundon.fm
- media.rss.com, booksreader.space

## Blocked Roles
Generic/role-based addresses:
- info, support, admin, contact, team, marketing, press, no-reply, noreply, hello

## Results from iTunes Search
- options strategy: 10 results (incl. The Option Alpha Podcast, Investing With IBD, Top Traders Unplugged)
- wheel strategy: 6 results (incl. Options Boot Camp, Wealth Building With Options)
- thetagang: 1 result (THETA GANG)
- 0dte options: 10 results (incl. Options Boot Camp, The Options Millionaire)
- gamma exposure: 10 results (incl. The Option Alpha Podcast, Gamma On)

## Podcast Feeds Processed
1. The Option Alpha Podcast - https://rss.buzzsprout.com/872194.rss
2. THETA GANG - https://media.rss.com/thetagang/feed.xml
3. Options Boot Camp - https://rss.libsyn.com/shows/36482/destinations/94777.xml
4. Wealth Building With Options - https://feed.podbean.com/wealthbuildingwithoptions/feed.xml
5. Stock Market Options Trading - https://feeds.captivate.fm/stock-market-options-tr/
6. The Options Millionaire - https://rss.buzzsprout.com/2228891.rss
7. Options Insider Radio Network - https://radionetwork.libsyn.com/rss
8. How to Trade Stocks and Options Podcast - https://anchor.fm/s/4556064/podcast/rss
9. The Disciplined Traders Podcast - https://anchor.fm/s/e8a85744/podcast/rss

## Emails Extracted & Validated
Raw emails found (before filtering):
- joonie@thetagang.com (THETA GANG episodes) ✓
- Eric O'Rourke (Stock Market Options Trading managingEditor) 
- ben@wingmantracker.com (Stock Market Options Trading episode) ✓
- peter@optionswealthacademy.com (The Options Millionaire episodes) ✓
- Peter@optionswealthacademy.com (variant case) 
- questions@theoptionsinsider.com (Options Insider Radio Network) 
- TheOptionsGuy@Invest.Ally.Com (various cases) 
- Questions@TheOptionsInsider.com (various cases)
- theoptionsguy@invest.ally.com (lowercase variant)
- TheOptionsGuy@Invest.Ally.com (variant)
- TheOptionsGuy@invest.ally.com (variant)
- optionsguy@invest.ally.com (variant)
- Theoptionsguy@invest.ally.com (variant)
- Podcast@10minutestocktrader.com (How to Trade Stocks and Options host) ✓
- Christopher M. Uhl, CMA (How to Trade Stocks and Options author) 
- Brian Montes (The Disciplined Traders Podcast author)
- brian.montes@icloud.com (The Disciplined Traders Podcast episodes) ✓

## After Filtering & DB Check
Existing options-scout emails in DB: 2,997
SKIP (exists): ben@wingmantracker.com (already in DB)

New candidates inserted:
1. Joonie ThetaGang | joonie@thetagang.com | [options_trading, thetagang, podcast_host]
2. Peter OptionsWealth | peter@optionswealthacademy.com | [options_trading, podcast_host] 
3. Christopher Uhl | podcast@10minutestocktrader.com | [options_trading, podcast_host]
4. Brian Montes | brian.montes@icloud.com | [options_trading, podcast_host]

## Key Learnings
1. Podcast RSS remains a viable fresh source when GitHub commit harvesting is exhausted
2. Channel-level itunes:owner/email often yields host contact info
3. Episode descriptions frequently contain guest/host emails
4. Case variations of same email common (Peter vs peter, TheOptionsGuy vs theoptionsguy)
5. Blocking platform/CDN domains is essential to focus on personal emails
6. Email local-part recovery from handles not needed here - all had readable names

## Verification
All 4 new prospects confirmed in people_unified database:
- people.people records created with source='options-scout', status='new'
- people.emails records inserted with source='options-scout' 
- Tags properly set including options_trading and podcast-specific tags