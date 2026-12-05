# Session 2026-08-20 — Themes/Starters Batch 5

**Result:** 22 net-new prospects (people + emails) inserted. DB IDs 241487625–241487646.

**Repos scanned (9):**

| Repo | Depth | Raw authors | Qualified | Net-new | Notes |
|------|-------|-------------|-----------|---------|-------|
| jerryc127/hexo-theme-butterfly | 100 | 68 | ~10 | 1 (Dylan Lin dup, Jerry Wong dup) | Heavily CJK handle names (洛竹/王浩/冰梦/墨迹) — single-token, filtered by no-space rule. Mostly qq.com/163.com/foxmail emails. Low English-name yield. |
| onwidget/astrowind | 100 | 30 | ~20 | 0 net-new (all dupes) | Astro blog template. Contributors already in DB from prior Astro/SSG harvests. |
| mmistakes/so-simple-theme | 100 | 21 | ~15 | 0 net-new | Jekyll theme. Michael Rose + team all dupes. |
| sveltejs/kit | 300 | 59 | ~20 | 3 (Emilien Cosson, Mateusz Burzyński, +Scarab Systems dropped) | **Already mined** by Aug 14 pkm-markdown session (~20 net-new then). Re-scan mostly NAME_DUP. |
| nuxt/nuxt | 200 | 28 | ~15 | 8 net-new | **Best repo this session.** Vue framework contributors, good personal-email rate. Alexander Lichter (github@lichter.io), Harlan Wilton, Fabian Hiller, Khaled Waleed, Mehraz Morshed, Matej Černý, Vincent de Vreede, Benjamin Canac(dup). |
| shadcn/taxonomy | 100 | 11 | ~8 | 5 net-new | Next.js blog starter. Small but quality team. |
| StartBootstrap/startbootstrap-clean-blog-jekyll | 100 | 37 | ~25 | 1 net-new (Brian Exelbierd) | Jekyll theme. High dupe rate — overlaps Jekyll/theme ecosystem heavily. |
| leerob/site | 100 | 18 | ~12 | 7 net-new | Lee Robinson's blog starter. Good personal-email pool. |
| hugo-fixit/FixIt | 100 | 4 | 0 | 0 | DEAD — bot-only (Cell[bot], dependabot, github-actions). |

**Dupe rate: ~70%** — svelte/next/nuxt/Jekyll contributor pools now heavily overlap with prior harvests (Aug 13-17 SSG/CMS/theme batches).

**Filter artifacts handled:**
- `Brian (bex) Exelbierd` → stripped `(bex)` → "Brian Exelbierd"
- `Scarab Systems` dropped (company name, not a person)
- CJK single-token names (洛竹, 王浩, etc.) dropped by the "must contain ASCII space" name rule — consistent with the established first+last minimum bar
- `github@lichter.io`, `contact@emiliencosson.fr`, `hello@leog.me`, `dev@matejcerny.dev`, `hello@pavel.codes` kept — role-local-part but personal-name-domain (the individual's own domain), reachable

**Next targets (still fresh):**
- Hexo themes: ppoffice/hexo-theme-butterfly (main Butterfly repo, NOT the jerryc127 fork which was CJK-handle-dominated)
- Blog starters: gatsbyjs/gatsby-starter-blog, vercel next.js examples blog dirs, tailwindcss blog starter
- Ghost themes: TryGhost variants saturated — skip
- Astro themes: onwidget/astrowind done; try withastro/astro-examples blog
- Hugo themes: hugo-fixit/FixIt dead; try jpanther/congo already done (Aug 19)

**Sequence note:** MAX(id) was 241486296, seq was in sync (no drift at start). setval applied before insert as guard anyway.
