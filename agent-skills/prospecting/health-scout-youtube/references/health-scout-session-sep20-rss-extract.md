# Health Scout Sep 20 2026 — Apple Podcasts RSS Extraction

## Context
All direct channels (Reddit, Twitter, health forums) blocked in cron mode. HN→GitHub dead (0%). DB cross-reference exhausted (0 new human leads). Apple Podcasts + RSS was the sole productive channel.

## Session Results
4 new leads inserted via Apple Podcasts RSS feed email extraction:

| Name | Email | Podcast |
|------|-------|---------|
| Priss Tay | `taylormaemcdd@gmail.com` | Verona Angol RSS |
| Daryl Perry | `daryl@yourlevelfitness.com` | Daryl Perry RSS |
| Tiffany-Marie Lindsey | `MidlifeBodyReset@gmail.com` | Tiffany-Marie Lindsey RSS |
| Scott Benner | `scott@juiceboxpodcast.com` | Scott Benner RSS |

**DB change:** health-scout people 3,094 → 3,098 (+4). Emails 2,756 → 2,760 (+4).

## Failed Feeds (0 emails extracted)
- Verona Angol (rss.buzzsprout.com/2147789.rss) — 0 clean emails
- Laura Hargrave (feed.podbean.com/laurarimmer/feed.xml) — 0 clean emails
- Ashley Braden (feed.podbean.com/specialkindofmotherhood/feed.xml) — 0 clean emails

## Apple Podcasts Search Results (Sep 20)
Successful searches via `curl -s -o /tmp/file "https://itunes.apple.com/search?term=X&entity=podcast&limit=10"`:
- `GLP-1 weight loss podcast` — 10 results (Verona Angol, Ana Reisdorf, Priss and Tay, Cindi Stickle, Laura Hargrave, Phill Double L, Daryl Perry, Tiffany-Marie Lindsey)
- `blood sugar glucose monitoring podcast` — 6 results (Paul Saladino MD, Scott Benner, Harper Spero, Melanie Avalon, Barbell Medicine, iHeartPodcasts)
- `semaglutide doctor weight loss podcast` — 10 results (Melanie Avalon, Dr. Eric Berg DC, Rip Esselstyn, The Curbsiders, The Fasting Method, etc.)
- `inflammation health coach podcast` — 1 result (Ashley Braden)

## Key Observations
1. Some feeds yield 0 clean emails despite having podcasts (RSS feed structure variation)
2. Feed domains matter: Buzzsprout, Anchor, Podbean, RedCircle, Libsyn all produce emails but with different XML structures
3. The `is_rss_artifact()` filter is critical — feeds contain disclaimer text that creates email-like strings
4. Name alignment check (first/last name substring in email local part) effectively identifies host emails