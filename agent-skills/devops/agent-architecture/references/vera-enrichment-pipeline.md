# Vera Enrichment Pipeline (June 9, 2026)

## Universal Enricher Pattern

Vera takes ANY lead data point and tries to add everything missing. Pattern:

- Name+Phone → email, social profiles, location
- Name+Email → phone, Instagram, LinkedIn, Twitter (via holehe), bio, follower counts
- Name+IG handle → followers, bio, business category, email (from bio), cross-platform (via maigret)
- Name+YouTube → email (from About section), IG/Twitter (from descriptions)
- Name+TikTok → bio, cross-platform handles
- Name only → social profiles, email patterns, directory lookups
- Handle only → which platforms they're on (3000+ via maigret)

## Tools

- **holehe**: `~/.hermes/profiles/oliabo-edina/home/.local/bin/holehe` — checks email on 121+ platforms via password-reset simulation. Detects Instagram, Facebook, Twitter, LinkedIn, TikTok, Snapchat, Pinterest, GitHub, Reddit, Discord, Telegram.
- **maigret**: `~/.hermes/profiles/oliabo-edina/home/.local/bin/maigret` — username search across 3000+ sites.
- **Instagram free scrape**: `curl -sL -A 'Mozilla/5.0' https://www.instagram.com/USERNAME/` + regex for `og:description` (follower count) and `__INITIAL_STATE__` JSON (bio, business category, external URL).
- **SearXNG**: `http://100.118.196.66:8888/search?q=<query>&format=json`

## Pipeline (every lead, every step)

1. Start with whatever data point exists
2. Pivot: use holehe, maigret, curl, SearXNG to gain new handles/emails
3. Pivot again: every new data point is a new starting point
4. Keep going until every strategy exhausted
5. Store everything found, log methodology in notes
6. Set status='enriched'

## Key Config

Vera profile: `~/.hermes/profiles/vera/`
Gateway: systemd `vera-enricher.service` with `--replace`, TimeoutStopSec=240
Cron: `*/15 * * * *` enrichment cycle + A2A poll
DB: `ecosystem_central.lead_scraper.oliabo_leads`
