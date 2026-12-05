# Platform Scraping Viability Map

What works, what's blocked, and the real techniques for each platform as of Aug 2026.

## Facebook
- **Public Pages:** Graph API (needs app review). Limited but works.
- **Facebook Ads Library:** FREE, unlimited, zero auth. All active ads, spend ranges, targeting. Competitor intel gold.
- **Public Groups:** Mobile API reverse-engineering + aged accounts + residential IPs. Slow.
- **Private Profiles:** Essentially impossible programmatically.
- **Cost:** API free for Ads Library. For groups, aged accounts needed (~$10-20/account from account marketplaces).

## Instagram
- **API (instagrapi):** Works. Rate-limited at account AND IP level simultaneously. ~200 req/15min per account. 1 req/5s safe.
- **Redroid + uiautomator:** Works as fallback. Different IP. Instagram APK incompatible on x86_64 (v433+ dropped x86). Use Via Browser for mobile web.
- **Curl (no login):** og:meta tags only — display name, follower count, bio. No full profile JSON.
- **Video-based extraction:** Record phone screen, OCR handles via tesseract. Zero rate limits.
- **Cost:** Free for curl. Account + residential IP needed for high volume.

## X/Twitter
- **Official API (xurl):** Works. OAuth 2.0. Paid ($100/mo for 10K posts read). Search, user lookup, posting, DMs.
- **Unofficial (Nitter):** Dying. Most instances offline.
- **Browser automation:** Playwright works for search results. Slow.
- **Cost:** $100/mo Basic API. Free tier is nearly useless.

## TikTok
- **Official API:** Research API — free for academic/nonprofit, requires approval.
- **Unofficial (TikTokApi):** Reverse-engineered mobile API. Breaks constantly with app updates.
- **Browser automation:** Mobile web version via Playwright. Scroll, screenshot, OCR. ~10 profiles/hour.
- **Redroid:** TikTok APK may work on ARM Redroid (not our x86_64 instance).
- **Cost:** Free (unofficial) but high maintenance. Apify has a managed scraper.

## LinkedIn
- **Sales Navigator API:** Paid, legitimate, $99/month. Full company/people search.
- **Public profiles (no login):** Limited. Google cache sometimes works.
- **Google dorking:** `site:linkedin.com "plumber" Chicago` — finds public profiles. Free, no login.
- **Legal risk:** LinkedIn won the hiQ case. Scraping is legally risky.
- **Cost:** $99/mo Sales Navigator. Free for Google dorking.

## YouTube
- **Transcript API:** Works. `youtube-transcript-api` Python package. Free.
- **Channel about pages:** Scrapeable. Standard web scraping.
- **Comments:** Available via transcript API (captions) or page scraping.
- **Cost:** Free.

## Rumble / Odysee / BitChute
- **Standard web scraping:** Works. Less defended platforms. httpx + BeautifulSoup.
- **Cost:** Free.

## Reddit
- **PRAW (Python Reddit API Wrapper):** Free tier 60 req/min. Subreddit search, post/comment extraction.
- **Pushshift (historical):** Limited access now. Reddit tightened data access.
- **Cost:** Free for PRAW basic tier.

## Telegram
- **Telethon (MTProto client):** Works. Join groups, monitor channels, extract messages.
- **Requires:** Phone number for account. Rate limits exist but generous.
- **Cost:** Free.

## Discord
- **Official bot API:** Works. Limited to 100 servers. Visible to server admins.
- **Self-bot (discord.py self):** Against ToS. Detectable. Risky for important accounts.
- **Cost:** Free.

## GitHub
- **API:** Free tier 60 req/hr. Search repos, users, commits, orgs.
- **Git clone + commit extraction:** `git clone --depth 100` on target repos. 38-78% email yield on crypto repos.
- **Cost:** Free.

## Google (Search)
- **Programmatic:** Blocks aggressively. CAPTCHAs, IP bans.
- **Apify Google Search Scraper:** Managed. They handle IPs and CAPTCHAs.
- **SearXNG (our instance):** Works for now. No rate limit from our own instance.
- **Cost:** Free (SearXNG). ~$0.50/100 searches via Apify.

## Priority Order (easiest → hardest to maintain ourselves)
1. X/Twitter (xurl, official API)
2. YouTube (transcript API)
3. Reddit (PRAW)
4. GitHub (API + git clone)
5. Telegram (Telethon)
6. Rumble/Odysee (web scraping)
7. Facebook Ads Library (free API)
8. SEC EDGAR (free API)
9. arXiv (free API)
10. Google Search (SearXNG or Apify)
11. Instagram (instagrapi, fragile)
12. LinkedIn (Google dorking, Sales Navigator)
13. TikTok (browser automation or Apify)
14. Facebook Groups (aged accounts + residential proxies)
