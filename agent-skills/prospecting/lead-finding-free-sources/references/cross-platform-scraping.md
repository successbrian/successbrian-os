# Cross-Platform Lead Scraping (June 9, 2026)

Free, publicly accessible social media and web sources for finding real person leads. No login required unless noted.

## TikTok — Best Free Social Source

TikTok profiles are fully accessible via curl. Follower counts, bios, video counts, and following counts are in the HTML.

**Profile scrape:**
```bash
curl -s --max-time 10 'https://www.tiktok.com/@drstevengundry' \
  -H 'User-Agent: Mozilla/5.0 (Linux; Android 14)'
```
Follower count, following, heart count, video count all extractable via regex from the raw HTML.

**Search (keyword → users):**
TikTok's search API works without login for keyword → user discovery. SearXNG can also search `site:tiktok.com @handle` for cross-references.

**Status:** Verified working. @drstevengundry showed 54,900 followers, 386 videos, 164,800 total likes.

## Pinterest — Partial Profile Data

Pinterest profile pages return follower counts and board data in the HTML.

**Profile scrape:**
```bash
curl -s --max-time 10 'https://www.pinterest.com/drstevengundry/' \
  -H 'User-Agent: Mozilla/5.0'
```
Follower counts and some metadata are accessible. Less comprehensive than TikTok but useful for cross-referencing.

## Reddit — Full JSON API

Reddit user profiles and subreddit data are fully accessible via their JSON API. No authentication needed, generous rate limits.

**User profile:**
```bash
curl -s 'https://www.reddit.com/user/username/about.json'
```

**Subreddit search (for finding ex-MLMers):**
```bash
curl -s 'https://www.reddit.com/r/antiMLM/search.json?q=Sipology&restrict_sr=1'
```

**SearXNG for cross-site Reddit mentions:**
```
site:reddit.com Sipology, site:reddit.com "was with" "MLM"
```

## X/Twitter — Fully Locked

X/Twitter is JS-rendered. No public API. No guest token endpoint. No profile data accessible via curl. Dead end for free scraping.

## YouTube — Partially Accessible

YouTube channel pages are JS-rendered but:
- SearXNG can find YouTube channels/videos mentioning specific keywords
- Video descriptions sometimes contain Instagram handles, emails, or other contact info
- Comment sections contain self-identifying ex-distributors
- Channel About pages (when cached) may have contact info

Best approach: SearXNG search for site:youtube.com + keyword, then curl individual video pages for description content.

## Facebook / LinkedIn / Instagram (logged-out)

All three are fully blocked without login. No profile data, no follower lists, no search results accessible.

- **Instagram** works with a valid session (see IG daemon) but rate limits aggressively
- **Facebook** and **LinkedIn** require authentication even for public profiles

## General Scout Source Rotation

For agents that need to cast a wide net (the "General Scout" agent type), rotate through these sources each 15-min cycle:

1. **Local news** — SearXNG "promoted" OR "appointed" OR "new hire" OR "joined" site:startribune.com (with city names)
2. **Eventbrite** — curl event listing pages, extract organizer names from event detail pages
3. **Craigslist resumes** — Open individual resume/gig postings, extract names and contact info from posting bodies
4. **Business filings** — SearXNG for business license applications, LLC filings in target cities (public record)
5. **Podcast guests** — SearXNG "podcast" + "interview" + city name (guests are often local experts/consultants)
6. **Local "best of" lists** — SearXNG "40 under 40" + city, "Best of" + city, "rising star" + city
7. **Church/school staff directories** — Simple static HTML pages with names, roles, emails
8. **Chamber of commerce new members** — Press releases about new chamber members (names + business names)

Each cycle picks ONE source. If a source produces 0 leads after 3 attempts, deprioritize and focus on what works.
