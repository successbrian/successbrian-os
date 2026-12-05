# Blog Scout — Aug 24, 2026 (cron, fresh cross-category batch)

## Result
97 net-new prospects inserted (DB IDs 263475469–263475565). All real name + personal email.
`source='blog-scout'`, `tags=['blogger']`, `status='new'`.

## Repos harvested (8, all cloned clean, no auth-gates)
| Repo | Depth | Raw author-lines | Category |
|------|-------|------------------|----------|
| vercel/examples | 200 | 45 | monetization/payments starters |
| prose/prose | 200 | 75 | CMS editor (GitHub prose) |
| victoriadrake/hugo-theme-introduction | 150 | 68 | Hugo theme |
| amazingrise/hugo-theme-diary | 150 | 37 | Hugo theme |
| gohugoio/hugoDocs | 200 | 40 | Hugo docs (bloggers/content authors) |
| hexojs/hexo | 200 | 30 | Hexo SSG core |
| 11ty/eleventy | 200 | 24 | Eleventy SSG core |
| rstudio/blogdown | 200 | 16 | R bloggers (blogdown) |

## Funnel
335 raw author-lines → 159 post-filter candidates → 110 net-new (DB-deduped) → 97 after curation.

## Curated drops (13)
- **Company/institutional emails (12):** @silexlabs.org, @improving.com, @uni-giessen.de,
  @github.com, @olark.com, @daveramsey.com, @spry-group.com, @grammarly.com, @intel.com,
  @nomasystems.com, @sfc.wide.ad.jp, @x-ion.de.
- **Initials-only first name (1):** "J.P. Le Cavalier".
- Name fixes: "Darren J. de Lima"→Darren de Lima, "Juan D. Jara"→Juan Jara.
- Name-level dup caught in-batch: "Rebeca Méndez Barallobre" (@nomasystems.com) vs
  "Rebeca Méndez" (scullymb@gmail.com) — kept the personal-email variant.

## Notable finds
- Ben Balter (GitHub, dropped — company email), Ciro Santilli, Baoshuo Ren,
  Yihui Xie (rstudio/blogdown author, name-dupe skip), Maëlle Salmon (rOpenSci).

## CRITICAL PITFALL — insert idempotency (NEW)
Re-running `insert_0824c.py` a second time (e.g. to re-capture stdout) **created 97 duplicate
people+emails**, because the dedup flags in `net_new_*.json` are computed BEFORE the first
insert and go stale immediately. The email `ON CONFLICT DO NOTHING` did NOT suppress duplicates
because `people.emails` has **no unique constraint on `email`** (only on `id`). Fix: the insert
script must re-check DB-dedup at insert time (query emails by email, people by name) OR the
runner must not re-run the same insert twice. Verified `people.emails` schema: no UNIQUE(email).

## CRITICAL PITFALL — cleanup of accidental duplicates is expensive
The duplicate people were auto-claimed by the ecosystem within seconds: `holehe_task_generator`
created 97 `holehe_enrich` tasks and a phone enricher added 3 phones per batch. Cleanup order
that worked (in ONE transaction):
1. `ALTER TABLE people.pipelines DROP CONSTRAINT pipelines_email_id_fkey;` (NOT VALID, no index,
   70M-row table → this FK makes any `DELETE FROM people.emails` pathologically slow)
2. `DELETE FROM people.tasks` (97) → `people.phones` (3) → `people.emails` (97) → `people.people` (97)
3. Re-add the FK as `NOT VALID` (exact original state).
- `people.phones` delete triggered a ~70M-row scan per phone via `pipelines_phone_id_fkey`
  (VALID but no index on `pipelines.phone_id`) — the 3 phone deletes alone took ~4m50s.
- `people.pipelines` ≈ 70.7M rows. `pipelines_email_id_fkey` is NOT VALID and unindexed.

## Working pipeline files (ephemeral, /tmp/blogscout/)
- `clone_filter_0824c.py` (stage 1+2+3) — clone + `git log --format='%an|%ae'` → filter → DB dedupe → net_new_0824c.json
- `insert_0824c.py` (stage 4) — curated drops + name fixes + psycopg2 RETURNING id insert
