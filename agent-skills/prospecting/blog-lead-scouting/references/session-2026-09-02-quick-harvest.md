# Session 2026-09-02 — Quick Targeted Repo Harvest (Workflow F)

## Run result
- **9 net-new clean** inserted via quick targeted repo harvest.
- Source `blog-scout`, tags `['blogger']`, status `new`/`enriched`, `primary_email` backfilled.
- DB total after run: 12,384 blog-scout entries.

## Repos harvested (direct clone, depth=50)
| Repo | Authors | New Inserted |
|------|---------|--------------|
| sindresorhus/awesome | 37 | Akash Gowda, Andrew Barnes, Pádraic Slattery |
| sindresorhus/awesome-nodejs | 28 | Shane Dowling |
| sindresorhus/awesome-electron | 31 | Bob Conan |
| TryGhost/Ghost | 10 | Evan Hahn |
| Deep0Thinking/2nd-Minima | 5 | Dikshant Neupane |
| antshaavel22/ksa-blog | 3 | Ants Haavel |
| Dantechdevs/receipt-client-management-system | 7 | Daniel Ngwasi |

## Key findings

### Environment is fully blocked for social/forum sources
- **Reddit**: JSON API returns empty / JS challenge. Browser navigation hits JS challenge.
- **Twitter/X**: No accessible API or frontend from this environment.
- **SearXNG**: Returns irrelevant dictionary/Wikipedia results for blog queries; effectively unusable for prospect discovery.
- **Indie Hackers**: Search UI loads, but user profiles return empty pages with no public emails exposed.
- **Hacker News**: `hackernews_blog_scout_phase1.py` runs but all 9 found prospects were already in DB (0 inserts).

### GitHub direct clone is the only reliable path
- `blog_scout_personal_blogs.py` runs 60+ search queries and hits GitHub API rate limits (10 req/min unauthenticated), causing multiple 65s waits and cron timeouts.
- **Workaround**: Skip API discovery entirely. Directly clone 6–10 high-value blog-related repos at `--depth=50` and extract authors. This avoids rate limits and completes in ~2–3 minutes.

### Quick-harvest recipe (Workflow F)
1. Pick 6–10 repos from high-yield categories (SSG/CMS, curated awesome-lists, personal blogs).
2. Shallow-clone each at `--depth=50` (depth 2000 unnecessary for these).
3. Extract `git log --format='%an|%ae' | sort -u`.
4. Filter: reject `noreply.github.com`, `example.com`, `.local`, `localhost`, `github.com`, company domains, non-person names.
5. Dedupe by email + name against `source='blog-scout'` only.
6. Insert via 3-step pattern: `INSERT people.people → SELECT id → INSERT people.emails → UPDATE primary_email`.

### Deduplication is now the bottleneck
- Most candidates from popular repos are already in the DB (12K+ blog-scout entries).
- Session yielded 75 filtered candidates from 167 raw authors, but only 9 were net-new.
- Future runs should diversify repo selection to less-harvested niches.

## Next run guidance
- Do NOT re-sweep the same repos (sindresorhus/awesome*, TryGhost/Ghost) soon.
- Rotate to fresh blog-adjacent repos: `GhostCMS/ghost`, `getgrav/grav`, `payloadcms/payload`, `directus/directus`, `sanity-io/sanity`, `jekyll/jekyll`, `gohugoio/hugo`, `withastro/astro`.
- For personal blogs, search GitHub for `topic:blog`, `topic:personal-website`, `topic:indieweb` sorted by recently updated, then clone directly without API search.