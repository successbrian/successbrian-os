# CloudFlare Block Workaround (Jul 20, 2026)

## Problem
YellowPages.com and similar business directories block automated scraping with CloudFlare protection.

## Observed Behavior
```bash
curl https://www.yellowpages.com/fresno-ca/gyms
# Returns: "Attention Required! | Cloudflare" with Ray ID challenge
```

## Impact
- Business directory scraping for gyms, yoga studios, wellness centers is blocked
- Must use alternative sources: NPI Registry API, Instagram API, direct website scrapes

## Alternative Sources That Worked
1. **NPI Registry API** - Healthcare providers with phones (no emails)
2. **Instagram Web API** - Business profiles with bio/category info
3. **Chamber of Commerce RSS feeds** - Event/news announcements

## Recommendation
When CloudFlare blocks a target site:
1. Try alternative sources (NPI, Instagram, RSS)
2. Log the blockage and continue
3. Focus on sources with public APIs that don't implement bot protection