# Session 2026-09-02 — Fresh Personal-Blog Repo Harvest (Round 14)

## Result
- **17 net-new** bloggers (16 + 1 from a prior stage) inserted via the 3-stage pipeline
  (clone-extract → filter-dedupe → insert-netnew), source `blog-scout`, tags `['blogger']`.
- DB total after run: **12,401** blog-scout entries (17 created today, 3,934 with `primary_email`).

## Key finding: Sep 2 "next run guidance" SSG/CMS repos are NOW saturated
The repos named in `session-2026-09-02-quick-harvest.md` as "next run guidance"
(`payloadcms/payload`, `directus/directus`, `sanity-io/sanity`, `strapi/strapi`,
`getgrav/grav`, `withastro/astro`, `jekyll/jekyll`, `gohugoio/hugo`) produced only
**1 net-new** (Jash Ramde Karangiya, directus/directus) from **3,691 raw authors**.
These core SSG/CMS contributor pools are exhausted — do NOT re-sweep.

## New high-yield recipe: GitHub `sort=updated` topic search → personal-blog repos
The winning move this run was discovering **fresh, small, recently-updated** repos via
the GitHub search API sorted by `updated` (NOT `stars` — star-ranked repos are all
already harvested):

```
GET /search/repositories?q=<topic>&sort=updated&order=desc&per_page=25
```

Topics that yielded: `topic:blog`, `topic:personal-website`, `topic:indieweb`,
`topic:blogging`, `topic:blog-engine`, `topic:astro-blog`, `topic:hugo-blog`,
`topic:jekyll-blog`, `topic:newsletter`, `topic:writing`.

Then filter to `stargazers_count < 3000` (megarepos are saturated), clone a curated
batch of ~40 personal `*.github.io` / personal-site repos at `--depth=50` (small
engines at depth 100), extract `git log --format='%an|%ae'`, and run the standard
filter-dedupe + insert-netnew stages.

**Yield: 41 repos → 32 filtered candidates → 18 net-new → 16 inserted** (2 dropped as
name-variant dups: "Asc Ho" = "Ascend Ho"; "Blottiere Paul" = "Paul Blottiere").

Representative net-new: David Gasquez, Tomáš Sláma, Samanta Fluture, Nino van der Mark,
Heydar Soudani, Benjamin Wuethrich, Alberto Barrago, and the Geotribu GIS blog cluster
(Paul Blottiere, Marc Ducobu, Guilhem Allaman, Camille Monchicourt).

## Pitfalls
- `sort:updated` placed inside the `q=` string (e.g. `q=topic:blog+sort:updated`) is a
  BUG — it URL-encodes to a literal term and returns 0 results. Pass `sort=updated` as a
  separate query param, keep `q=topic:blog` clean.
- Name-variant duplicates within a batch (same email, reversed/truncated name) are NOT
  deduped by `filter-dedupe.py` (it keys by name). Drop the weaker variant in
  `insert-netnew.py` `drop_names` before inserting.
- Personal blogs are usually single-author; the author's git email is often a real
  personal address (not `@users.noreply.github.com`), so yield-per-repo is 1-2 but
  net-new rate is high because the repos themselves were never harvested.

## Next run
- Rotate to the NEXT page of `sort=updated` results (fresh_repos.json already holds 208;
  ~170 remain uncloned after this run's 41).
- Add topics: `topic:personal-blog`, `topic:blogging-platform`, `topic:notes`,
  `topic:digital-garden`, `topic:zine`, `topic:essay`.
