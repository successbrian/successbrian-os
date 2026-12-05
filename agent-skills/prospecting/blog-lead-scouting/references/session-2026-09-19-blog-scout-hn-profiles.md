# Blog Scout Session — Sep 19, 2026 (HN Profile Email Extraction)

## Source State Confirmed
- Reddit: BLOCKED (403)
- Mastodon: ALL instances DEAD (403)
- GitHub API: DEAD (403 after 2 unauthenticated requests)
- HN Algolia profiles: ~17% yield for blog-intent story author profiles (5/30)
- HN story-page mailto: 0/8 (confirmed dead)
- Podcast RSS: timeout at 300s in cron
- Website author/about pages: all previously harvested (0 new from BloggersPassion, DaringGourmet, Kottke, FlavioCopes)

## Method Used
1. HN Algolia Python urllib (NOT browser_navigate) to search for blog-intent stories
2. For each story, check author's HN Algolia profile API for emails in `about` field
3. Also tried: visiting HN story URLs for mailto links on blog pages (0 yield)

## HN Profile Emails Found (all confirmed NOT in DB before insert)
| HN Handle | Email | HN Karma | Story Title | Name Derivation |
|-----------|-------|----------|-------------|-----------------|
| DaveChild | dave@aloneonahill.com | 228 | Comprehensive Index of Blog and Developer Income Reports | From website about page "Dave Child" |
| sawirricardo | ricardo@sawirstudio.com | 257 | Ask HN: Ethical ads providers to monetize personal blog | Twitter @RicardoSawir |
| TeMPOraL | hn@jacek.zlydach.pl | 115,454 | Ask HN: Why there is so much advertising crap around? | Domain jacek.zlydach.pl |
| Johngibb | johngibb@gmail.com | 603 | Simple Blogging via Git Push | Email/username Johngibb |
| simplegeek | waqas.younas@gmail.com | 1,078 | Ask HN: How to best organise writing on one web-page | Email waqas.younas; blog: wyounas.github.io |
| ajeet_dhaliwal | ajeet@tesults.com | 1,541 | Show HN: CardPi - Showcase collections of content | Email/username ajeet_dhaliwal |

## Inserted into DB
All 6 inserted via /tmp/insert_blog_scout.py — IDs 290726506-290726511, all source='blog-scout', tags=['blogger'], status='new', primary_email populated.

## Already-in-DB Discoveries
- nic.kassis@gmail.com (person_id 290684458) — found during run but already in DB
- peterrenshaw@ioc.exchange — already in DB from unknown source (concurrent insert possible)

## Pitfall: Concurrent Insert Detection
peterrenshaw@ioc.exchange was already in DB when checked, despite not being from this run. Another agent/cron may have inserted it concurrently. Always verify email NOT in DB via SQL before assuming a prospect is new, even after a prior check in the same session.

## Key Learning: HN Profile Targeting
Random HN profile scans yield 0% emails. HN profiles of blog-intent STORY AUTHORS yield ~17%. The difference is targeting: search HN for specific blog/intent stories first, then check those story authors' HN profiles.
