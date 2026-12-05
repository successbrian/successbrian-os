# Blog-scout session — Aug 18, 2026 (Hugo themes frontier)

## Result
84 net-new prospects inserted (source='blog-scout', tag='blogger'). DB id range 238012261, 238013646–238013737. Zero data-quality issues.

## Batch 5 (Ghost themes / Jekyll themes / Astro) — SATURATED
Repos: onwidget/astrowind, TryGhost/Lyra+Headline+Journal+London, ppoffice/hexo-theme-butterfly (auth-gated), jerryc127/hexo-theme-butterfly, mmistakes/so-simple-theme, fromtheoutfit/jekyll-theme (auth-gated), HugoBlox/hugo-blox-builder (0), StartBootstrap/startbootstrap-clean-blog-jekyll.

**63 of 64 candidates were already in DB** (43 email dupes + 20 name dupes). Only 1 net-new (Ying-Shan Lin). The Aug 17c "Next targets" list was already harvested by an intervening un-documented session — the skill's yield table was stale. Lesson: dedup rate is the first signal of saturation; check it before running a second batch from the same category.

## Batch 6 (Hugo themes) — NEW HIGH-YIELD FRONTIER
| Repo | Qualified | Net-new |
|------|-----------|---------|
| luizdepra/hugo-coder | 48 | ~40 |
| htr3n/hyde-hyde | 27 | ~20 |
| zhaohuabing/hugo-theme-cleanwhite | 19 | ~15 |
| panr/hugo-theme-terminal | 13 | ~9 |
| kishaningithub/hugo-creative-portfolio-theme | 13 | ~9 |
| thegeeklab/hugo-geekdoc | 2 | 2 |
| TryGhost/Solo+Ease+Editorial+Massively | 18 | 0 (all Ghost-team dupes) |

TryGhost/Attila and buttondown-email/buttondown = auth-gated ("could not read Username").

**83 net-new, ~25% dupe rate.** Hugo themes tap end-users who fork a theme to customize their own blog — personal emails (gmail/protonmail/personal domains), near-zero overlap with SSG/CMS/headless-CMS harvests.

## Next Hugo theme targets (unharvested)
- gethugothemes/* (org with dozens of themes)
- theNewDynamic/* (more themes beyond ananke)
- panr/hugo-theme-hello-friend
- hugo-theme-cactus (monkeyWzr/hugo-theme-cactus)
- hugo-theme-anubis (mitrichius/hugo-theme-anubis)
- hugo-geekdoc at --depth=300
- more TryGhost theme variants (Attila retry via mirror, Ruby, Dawn, Source)

## Name-artifact / curation fixes this session
- Control-char name "^L^ King" (only_lwj@163.com) — strip \x00-\x1f before split.
- "Michael, Ze-Ren Chen" → drop "Michael," prefix (comma-split).
- "Huabing (Robin) Zhao" → strip parentheticals, not just [brackets].
- Company/org/institutional emails to drop: circleci.com, factor10.com, inputobjects.eu, sparkfabrik.com, catay.be, cea.fr, utoronto.ca, b-tu.de, bcs.org, zte.com.cn.
- Typo domain "gamil.com" (Terry Rod) — invalid, dropped.
- Multi-email maintainers (Easton Man, John Feminella, Nour Agha, Simon Hollingshead, Morgan Creekmore, Kaitlin Newson) — dedupe by name, keep one personal email.

## Insert path (current, working)
psycopg2 (system python3 2.9.12) via `host=/var/run/postgresql`, `INSERT ... RETURNING id` (id column now has nextval DEFAULT), `setval` to MAX(id) before bulk insert to guard sequence drift under msv_relative swarm. Email-level dedup first, then name-level (case-insensitive), both against DB AND within-batch (seen_email/seen_name sets).
