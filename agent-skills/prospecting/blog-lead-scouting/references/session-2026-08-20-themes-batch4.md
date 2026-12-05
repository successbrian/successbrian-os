# Session 2026-08-20 — Blog Starters + Theme Batch 4

8 repos cloned (`--depth=200`), 493 raw authors → 149 qualified → **105 net-new inserted** (106 net-new, dropped "Rammus Xu" pseudonym). DB IDs: 241231196–241231302.

| Repo | Qualified | Net-new | Verdict |
|------|-----------|---------|---------|
| timlrx/tailwind-nextjs-starter-blog | 71 | 65 | **GOLDMINE — new category: blog STARTERS.** Next.js blog starter used by thousands building personal blogs. Massive personal-email pool. 8% dupe rate. |
| hexojs/hexo-theme-landscape | 27 | 25 | HIGH — default Hexo theme, rich contributor pool, 7% dupe. |
| mmistakes/so-simple-theme | 23 | 6 | HIGH qualified but 74% dupe rate (Jekyll contributor pool now heavily overlapped). |
| onwidget/astrowind | 16 | 5 | MEDIUM — Astro theme, 69% dupe. |
| fluid-dev/hexo-theme-fluid | 5 | 2 | LOW — small core team. |
| jerryc127/hexo-theme-butterfly | 4 | 2 | LOW — thin at depth=200 (core team small, many contributors via i18n fork). |
| volantis-x/hexo-theme-volantis | 1 | 1 | LOW. |
| TryGhost/Lyra | 2 | 0 | DEAD — Ghost-team dupes (John O'Nolan email-existed, Sodbileg Gansukh name-dupe). TryGhost confirmed fully saturated. |

**Key learning:** `timlrx/tailwind-nextjs-starter-blog` is the new #1 blog-starter target — 65 net-new from a single repo with near-zero dupe. The "blog starter/template" category (not just themes) is largely untapped. Next targets: Next.js blog starters (timlrx forks, `theodorusclarence/nextjs-starter`, `leerob/site`), Gatsby starters, Nuxt/Next content starters, and other Hexo theme forks (jerryc127/hexo-theme-butterfly at depth=500 — the butterfly theme has a huge contributor base via its i18n ecosystem).

**Pitfalls reconfirmed:** full-table `SELECT lower(first_name), lower(last_name) FROM people.people` kills the connection (205M rows) — dedupe by email (people.emails, 2.47M rows) + name dedupe against `source='blog-scout'` subset only (fast). psycopg2 + RETURNING id works cleanly (105/105 emails linked, 0 misaligned names).
