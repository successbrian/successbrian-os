# Session 2026-09-15: Website Author Pages as Primary Method

## Context
Full-source blog scout run on Sep 15 2026 cron. All standard API sources exhausted/blocked simultaneously. Pivoted to website author/about pages as primary.

## Source Results (all sources tried simultaneously)

| Source | Yield | Time | Notes |
|--------|-------|------|-------|
| Website author/about pages | **8/8 (100%)** | ~5 min | PRIMARY — BloggersPassion (6), SmittenKitchen (1), Kottke.org (1) |
| Mastodon v2 | 1/1 | ~90s | Pat Forde @ si.com — corporate domain, Oliabo verify |
| GitHub API | 0 | 143s | Rate-limited at 60 req/hr unauthenticated (burst trigger) |
| HN Algolia API | 0 | ~10 min | No emails in user profiles |
| Reddit API | BLOCKED | N/A | 403 network security |
| web_search | 0 | N/A | Dictionary results, not forum content |

## Inserted Prospects

| Name | Email | Source |
|------|-------|--------|
| Anil Agarwal | anil@bloggerspassion.com | BloggersPassion/about |
| Bhavesh Jadhav | bhavesh@bloggerspassion.com | BloggersPassion/about |
| Rahul Kuntala | rahul@bloggerspassion.com | BloggersPassion/about |
| Yash Jain | yash@bloggerspassion.com | BloggersPassion/about |
| Diya Makwana | diya@bloggerspassion.com | BloggersPassion/about |
| Nirmala Santhakumar | nirmala@bloggerspassion.com | BloggersPassion/about |
| Deb Perelman | deb@smittenkitchen.com | SmittenKitchen/about |
| Pat Forde | Pat.Forde@si.com | Mastodon v2 |
| Jason Kottke | jason@kottke.org | Kottke.org/about |

## Key Findings

1. **GitHub unauthenticated rate limit is 60 req/hr**, not 10/min as documented elsewhere. Burst to /search/repositories + /repos/{owner}/contributors chain triggers 403 almost immediately. Makes GitHub API unreliable for multi-repo cron scouting without a token.

2. **Website author/about pages work even when ALL APIs fail**. Sites with /about/ pages that list team members have mailto: links with real names. Browser console extraction: Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(a => a.href).

3. **Mastodon v2 in cron mode yields very low** — 1 prospect per 90s runtime, often corporate domains (si.com). Only use as supplementary when GitHub is unavailable.

4. **HN profiles have no emails** in user about fields. Algolia API finds stories but not contactable author info.

## Prosite Extraction Targets

Blogs with /about/ or /authors/ pages likely to yield contacts:
- Any blog with a team page (multi-author publications)
- Solo blogger "about" pages (contact info in bio section)
- Authority blogs with editorial staff listed
- Examples confirmed working: BloggersPassion, SmittenKitchen, Kottke.org