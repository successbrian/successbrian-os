# Blog Scout — Round 5 (Aug 31, 2026): GitHub API Pivot + Manual Yield

## Yield result
**8 net-new people+emails inserted** (source='blog-scout', tags=['blogger','github-contributor']).
Total blog-scout prospects now: 11,516.

## What happened
The scheduled cron script (`blog_scout_cron_0830.py`) hit **GitHub API 403 rate limits** on keyword searches:
- Unauthenticated core API: 60 req/hr
- Unauthenticated search API: 10 req/min
- Topic searches worked; keyword searches (`blog theme`, `personal blog template`, etc.) 403'd

The cron script's Method 1 (GitHub Topic Search) found 101 unique repos but **0 qualified candidates** after filtering (mostly theme/framework repos with bot/company emails).
Method 2 (Podcast RSS, 15 blog-focused terms) yielded **0 qualified candidates** — business names, no personal emails.

## Pivot that worked (manual)
**Targeted GitHub API repo search** for personal-blog queries → shallow clone → commit author extraction:
```
Queries that yielded fresh single-author repos:
  "personal blog monetization"
  "blogging journey personal"
  "start blog personal journey"
  "niche blog template starter"
  "newsletter personal blog"
```
- 20 repos cloned, ~15 min total
- `git log --all --format='%an|%ae'` → unique author pairs
- Filter: real name (multi-word, no handle/bot/ALL_CAPS/underscore) + personal email
- Dedup against existing blog-scout emails + names
- 8 new qualified prospects inserted

## Repos that yielded prospects
| Repo | Author | Email | Type |
|------|--------|-------|------|
| saitejdot/CMS | Naga Sai Teja | bollimunthanagasaiteja@gmail.com | Personal blogging CMS |
| ali-alemami/ali-alemami.github.io | Ali Wsl | ali.alemame01@gmail.com | Personal portfolio/blog |
| joelhooks/joelclaw | Joel Hooks | joelhooks@gmail.com | Personal AI ops blog |
| purnasth/static-blogs | Purna Shrestha | crush9918@gmail.com | Personal static blog |
| AndySchlegel/my-personal-tech-blog | Drewis Dorner | drewis@dorner-it.de | Tech blog collaborator |
| dtownsend/insidedtsbrain-blog | David Townsend | dtownsend90@gmail.com | Next.js personal blog |
| Proskynete/eduardoalvarez.dev | Eduardo Álvarez Castañeda | eduardo.a1993@gmail.com | Engineering leadership blog |
| nicole-ilustre/nicole-ilustre.github.io | Nicole Ilustre | nicoleilustre2292@gmail.com | Programming journey blog |

## Filter additions validated
- `.local` domain emails are non-contactable (e.g., `brennan@brennans-macbook-air.local` from Round 4b) — **added to BAD_EMAIL_SUBSTRINGS**
- `googlemail.com` treated as company domain (filtered out `andy.schlegel23@googlemail.com`)
- `icloud.com` treated as company domain (filtered out `ananthm1327@icloud.com`)

## Script implications
- Cron script `blog_scout_cron_0830.py` needs: authenticated GitHub token OR pivot to repo-search queries
- Podcast RSS terms need refresh or deprecation (0 yield this round)
- `blog_scout_github.py` (targeted repo list) remains the most reliable pattern
- Consider adding `created_date = now()` to all INSERTs (Round 4b fix)

## Recommendation for next cron
Replace keyword-search section with targeted repo queries above. Keep topic searches (they don't 403). Add `.local` to email exclusion list. Deprecate or refresh podcast terms.