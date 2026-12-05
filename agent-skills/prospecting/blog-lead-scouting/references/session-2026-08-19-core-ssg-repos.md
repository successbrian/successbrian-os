# Blog-scout session — Aug 19 (core SSG repos + StartBootstrap + Eleventy + cleanwhite)

## Result
34 net-new prospects inserted (source='blog-scout', tag='blogger'), DB id 238330469–238330502.
14 name dupes + 25 email dupes skipped (heavy SSG/CMS overlap from prior harvests).
34/34 emails joined. Zero data-quality issues.

## Repos harvested (7 working / 0 failed, depth=300)
| Repo | Qualified | Net-new | Note |
|------|-----------|---------|------|
| jekyll/jekyll | 39 | ~14 | CORE repo — mostly core maintainers already in DB; long tail personal gmails net-new |
| 11ty/eleventy-base-blog | 29 | ~16 | Best fresh yield this run |
| zhaohuabing/hugo-theme-cleanwhite | 19 | ~0 | ALL email dupes — pool already saturated via other Hugo harvests |
| StartBootstrap/startbootstrap-clean-blog | 8 | ~3 | Fresh (Sam Artioli, Eirinaios Theodorou, Mohamed Safouan Besrour) |
| gohugoio/hugo | 8 | ~1 | Core Hugo — Shantanav Mukherjee email dupe, Alexandre Vaz/Christopher Hicks name dupes |
| panr/hugo-theme-hello-friend | 32 | 0 | re-harvest at 300 — all dupes (already done Aug 18b) |
| jpanther/congo | 74 | 0 | re-harvest at 300 — all dupes (already done Aug 19) |

## Saturation signals
- **zhaohuabing/hugo-theme-cleanwhite is SATURATED** — every qualified email already in DB (Huabing Zhao, Marcus Folkesson, Julien Riou, Graham Booker, etc.). The global Hugo-theme contributor pool is now cross-saturated.
- **jekyll/jekyll + gohugoio/hugo core are ~60% saturated** — the well-known core maintainers (Ashwin Maroli, Matt Rogers, Andrew Nesbitt, Parker Moore, Koichi Ito, Seth Falco, Bjørn Erik Pedersen, Joe Mooring) were already in DB from prior SSG sweeps. Only the long tail is net-new.
- Re-harvesting at deeper depth (200→300) yields ZERO incremental net-new on hello-friend and congo — the contributor pool tops out at ~200 commits. Stop re-harvesting these.

## Curated-drops this run (from raw harvest, not in insert list)
- Company/institutional: @sage.com, @lunit.io, @deeson.co.uk, @divio.ch, @ironsummitmedia.com, @gitlab.com, @circleci.com, @zte.com.cn, @fedoraproject.org, @freshpixels.pl, @clear-code.com, @coreitpro.com, @jugglerdigital.com, @iterative.co.nz, @cheerschopper.com, @b-tu.de, @networktocode.com, @cern.ch, @ufz.de, @wevioo.com, @traveloka.com, @lemundo.de, @ultimatesoftware.com, @aiyexpertsolutions.com, @veriphor.com.
- Role accounts: serbovets.translation@gmail.com.
- Typo domain: gamil.com (Safwan Ljd).
- Pseudonyms/artifacts: "Syntactic Sour", "Chanmi Lee | Kate", "P. Douglas Reeder", "Ke Zh", "Handrei Stoicescu", "William Entriken" (github.com@phor.net).
- Name normalization: "Koichi ITO"→"Ito" (title-cased).

## Next targets (unharvested, verified live Aug 19)
- StartBootstrap/* remaining repos (clean-blog done; try agency, sb-admin-2, grayscale, resume).
- 11ty/eleventy-base-blog at --depth=500 (only 300 used; more forks likely) — best remaining fresh pool.
- Astro themes: beyond onwidget/astrowind (done).
- Gatsby: gatsbyjs/gatsby-starter-blog + starter-default (large, likely unswept).
- Ghost theme variants beyond Ruby/Dawn/Source (all saturated) — skip TryGhost entirely.
- Hugo theme alt forks NOT yet touched: digitalcraftsman/* (other than cactus-theme), janraasch/hugo-bearblog, adityatelange/hugo-PaperMod (verify live).

## Insert path (unchanged, working)
psycopg2 via unix socket; setval to MAX(id) before bulk insert; INSERT...RETURNING id (id has nextval DEFAULT); email-level dedup (people.emails has only UNIQUE(person_id,email) — must check cross-person explicitly) + case-insensitive name dedup, both vs DB and within-batch.
