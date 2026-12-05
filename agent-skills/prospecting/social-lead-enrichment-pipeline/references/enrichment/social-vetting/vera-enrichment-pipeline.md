# Vera Enrichment Pipeline — Universal Lead Enrichment

Vera takes ANY lead data point and iteratively enriches it. Each new data point becomes a fresh pivot.

## Core Principle: Keep Going

For every lead, run ALL applicable strategies in sequence. Do NOT stop after one piece of data. Each new data point creates a new pivot. Stop only when every strategy has been exhausted.

## The 7 Enrichment Strategies

### 1. Name + Phone → Email + Social Profiles
- Reverse phone lookup via SearXNG (search area code + exchange + name)
- Search the number on whitepages.com, spokeo.com, truepeoplesearch.com
- Guess email patterns from the name (first.last@gmail.com, etc.) and check with holehe
- Search name + phone on social media: SearXNG `"name" "phone" site:facebook.com`

### 2. Name + Email → Everything
- **holehe EMAIL** — checks 121+ platforms (Instagram, FB, Twitter, LinkedIn, TikTok, Snapchat, Pinterest, GitHub, Reddit, Discord, Telegram)
- If holehe finds Instagram → curl `https://www.instagram.com/USERNAME/` for bio, follower count, business category, external URL
- If holehe finds LinkedIn → SearXNG for full profile (company, role, location)
- SearXNG the email directly for public profiles
- maigret any discovered handles

### 3. Name + Instagram Handle → Email + Cross-Platform
- curl `https://www.instagram.com/HANDLE/` — free public scrape: followers, following, posts, bio, business category, external URL, full name
- Bio often contains email, website, or contact info
- maigret HANDLE — check if same username exists on Twitter, LinkedIn, TikTok, Pinterest
- SearXNG the display name + location for contact info
- Try email patterns: many IG bio pages have contact buttons

### 4. Name + YouTube → Social Links
- curl the channel About page: look for email, social links in description
- Video descriptions often contain Instagram and Twitter handles
- Comment sections sometimes have contact offers
- maigret any discovered usernames

### 5. Name + TikTok → Cross-Platform
- SearXNG for handle + name to find other platforms
- TikTok bios often have Instagram, YouTube, and email links
- maigret the handle across 3000+ sites
- curl the TikTok profile URL for bio text

### 6. Name Only → Find a Starting Point
- SearXNG variations: `"full name" email`, `"full name" LinkedIn`, `"full name" Instagram`, `"full name" facebook`
- Try common email patterns (first.last@, firstlast@, firstlast123@)
- Check church staff directories, school directories, chamber of commerce listings
- If you find a social profile → pivot to strategy 3, 4, or 5

### 7. Social Handle Only → Platform Map
- maigret — check across 3000+ sites. Report which platforms have accounts.
- If Instagram is found → curl for bio + follower data
- SearXNG the handle for context

## Pipeline Flow

```
Input ──→ Strategy 1-7 (based on available data)
              ↓
       New data found? (email, handle, phone)
              ↓
         YES → Pivot: run applicable strategies with new data
         NO  → Proceed to next strategy
              ↓
       Repeat until all strategies exhausted
              ↓
       Store enriched record (status='enriched')
       Log methodology in notes field
```

## Tools Required

- **holehe**: email-to-social detection (121 platforms)
- **maigret**: username search (3000+ sites)
- **SearXNG**: http://100.118.196.66:8888
- **Instagram free scrape**: `curl -sL -A 'Mozilla/5.0' https://www.instagram.com/USERNAME/` + regex for `og:description` meta tags. Note: `__INITIAL_STATE__` JSON is often blocked by Instagram as of June 2026 — the og:meta tags (follower count, display name, bio) still work but the richer JSON payload may return 0 bytes or 403.

## Logging Pattern

In the lead's notes field, log what worked:
```
Enriched via: holehe → found Instagram (@handle). maigret → found Twitter, LinkedIn. SearXNG → found email from bio.
Tools working: holehe, maigret, curl-ig
Not working: SearXNG for name-only
```

## DB Target

- Database: `ecosystem_central`
- Table: `lead_scraper.oliabo_leads`
- Set `status='enriched'` when at least one verified new data point is added
- Store enrichment details in `metadata` (jsonb column)
