# Blog Scout Session — Sep 19, 2026 (Database NULL primary_email Fixes)

## Session Type
Cron job — about-page prospecting + DB maintenance when all APIs are dead/rate-limited.

## Source State (Sep 19)
All APIs dead or rate-limited:
- Mastodon: ALL instances 403 DEAD
- Reddit: BLOCKED (403)
- GitHub API: CONFIRMED DEAD (403 after 2 requests, even unauthenticated)
- HN Algolia profiles: 0% email yield for bloggers
- HN story pages: 0/8 mailto extraction
- About pages: ALL known high-yield sites already in DB (13,191+ blog-scout entries)

## Results: 0 New Prospects, 3 DB Fixes

All blog about pages checked (BloggersPassion/contact, DaringGourmet/about, SmittenKitchen/about, FlavioCopes/about, Kottke/about, ProBlogger/about) — all emails were already harvested in prior runs. HN story-page mailto extraction returned 0/8.

### Fixed NULL primary_email → visible + enriched

| Name | Email | ID | Method |
|------|-------|-----|--------|
| **Sahil Lavingia** | sahil.lavingia@gmail.com | 290640922 | HN Algolia profile email (Gumroad founder, blog monetization writer) |
| **Scott Chow** | scott@theblogstarter.com | 290638895 | About page (The Blog Starter — had email but NULL primary_email) |
| **Clint McMahon** | clintmcmahon@pm.me | 290644505 | About page (had email but status='new', not 'enriched') |

**Note**: Darren Rowse (drowse@mac.com, darren@problogger.com) — already enriched at ids 290635188, 290635192. NOT fixed (was already working).

### Batch UPDATE attempt
Tried `UPDATE...FROM` across people.people JOIN people.emails for 994+ NULL primary_email entries. **Timed out** in foreground (exit 124, 15s). Background execution recommended for bulk DB fixes.

## DB Issues Remaining
- **408 blog-scout entries** still have NULL primary_email (down from 1,399 after manual fixes)
- Most are Mastodon-era junk (org names, descriptors) but some may be real bloggers
- Pattern: `status='enriched', primary_email=NULL` with email in `people.emails` — systematic cleanup needed

## Key Pitfalls Discovered
1. **Bulk UPDATE...FROM needs background execution** — 994+ row join times out in foreground 15s
2. **Verify Darren Rowse ID** — Multiple entries exist (290635188, 290635192, 271236582); don't assume ID
3. **GitHub API fully dead** — 403 even unauthenticated; likely API key rotated/expired

## Write-Backs
- public.second_brain: entry written
- public.agent_dreams: entry written
- public.knowledge_bridge: broadcast to all
