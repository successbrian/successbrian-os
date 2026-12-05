# Session 2026-08-24b — GitHub Pages default themes + Hugo docs themes

**Cron run.** 8 fresh repos, `--depth=100`, `git log --format=%an|%ae`, strict filter → 46 net-new inserted (DB IDs 263427582–263427627). `source='blog-scout'`, `tags=['blogger']`, `status='new'`. Verified 46 people + 46 linked emails.

## Yield table

| Repo | Raw | Qualified | Verdict |
|------|-----|-----------|---------|
| matcornic/hugo-theme-learn | 84 | 51 | HIGH — Hugo docs theme, rich contributor pool |
| rhazdon/hugo-theme-hello-friend-ng | 109 | 42 | HIGH — Hugo theme, rich pool |
| pages-themes/slate | 18 | 13 | MEDIUM — GitHub Pages default theme |
| pages-themes/cayman | 21 | 12 | MEDIUM |
| pages-themes/minimal | 20 | 12 | MEDIUM |
| vimux/mainroad | 21 | 9 | MEDIUM |
| onweru/compose | 15 | 9 | MEDIUM |
| hugo-fixit/FixIt | 4 | 0 | DEAD at depth=100 — thin, maintainer-dominated |

## New category: `pages-themes/*` org (GitHub Pages default Jekyll themes)

The `pages-themes` org hosts the ~13 default GitHub Pages Jekyll themes (cayman, slate, minimal, dinky, architect, hacker, leap-day, merlot, midnight, tactile, time-machine, modernist). Heavily used → rich contributor pools, near-zero overlap with prior SSG/CMS/theme harvests.

**Remaining unscanned:** dinky, architect, hacker, leap-day, merlot, midnight, tactile, time-machine, modernist.

## Name-cleanup artifacts (new — not covered by existing comma-split)

- **Space-separated surname-first (no comma):** `Delaby Pierre` → `Pierre Delaby`. The existing `Austin, Robert` comma-reorder does NOT catch space-separated surname-first. Needs a manual correction map.
- **Middle-initial lumped into last name:** `Lucian I. Last` → `Lucian Last`; `Ted M. Young` → `Ted Young`. First-word split leaves `I. Last` / `M. Young` as last_name. Drop trailing single-letter initial words from the last-name field.

## Insertion notes

- psycopg2 2.9.12 (system python3) confirmed working against people_unified via unix socket, `RETURNING id` clean.
- `people.people.id` now has `nextval('people.people_id_seq')` DEFAULT — omitted-id INSERT + `RETURNING id` works with no explicit NEXTVAL. (The old "no DEFAULT sequence value" note in SKILL.md is stale; schema was fixed.)
- setval guard before bulk insert remains cheap insurance under concurrent msv-swarm load.

## Notable finds

Nina Zakharenko (nzakharenko@gmail.com, Python speaker), Bauke Scholtz (balusc@gmail.com, JSF expert), Zhao Xiaojie / linuxsuren (linuxsuren@gmail.com).
