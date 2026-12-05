# Blog-scout session — Aug 19, 2026 (Hugo/Jekyll/Ghost theme frontier)

## Result
75 net-new prospects inserted (source='blog-scout', tag='blogger'). DB id range 238242089–238242169 (non-contiguous).
26 name dupes + 28 email dupes skipped (Ghost-team + SSG/CMS overlap). Zero data-quality issues; 75/75 emails joined.

## Repos harvested (9 working / 0 failed)
| Repo | Qualified | Net-new | Notes |
|------|-----------|---------|-------|
| jpanther/congo | 63 | ~46 | **Standout** — Hugo theme, rich global end-user pool, personal emails |
| vjeantet/hugo-theme-casper | 23 | ~15 | Hugo Casper port, strong personal-email rate |
| chrisrhymes/bulma-clean-theme | 13 | ~8 | Jekyll theme |
| poole/hyde | 10 | ~3 | Jekyll theme (Mark Otto/Parker Moore/Chris Wheatley/John Lauck all DB dupes) |
| digitalcraftsman/hugo-cactus-theme | 10 | ~4 | Hugo cactus fork (Bjørn Erik Pedersen = Hugo author dupe) |
| TryGhost/Ruby | 7 | 0 | All Ghost-team dupes |
| TryGhost/Dawn | 9 | 0 | Ghost-team dupes (Kevin Ansfield @ghost.org dropped) |
| TryGhost/Source | 9 | 1 | Saxon Douglass net-new; rest Ghost-team dupes |
| hugo-fixit/FixIt | 1 | 0 | DEAD — solo (Andreas Deininger, already in congo harvest) |

## Saturation / curation notes
- **TryGhost/Ruby+Dawn+Source are fully saturated** — same Ghost-team contributor pool as Casper/Headline/Lyra (John O'Nolan, Hannah Wolfe, Aileen Booker, Steve Larson, Sodbileg Gansukh, Mark Stosberg, Cathy Sarisky). Skip all remaining TryGhost theme variants.
- **hugo-fixit/FixIt is dead** — effectively single-contributor.
- Company/institutional emails dropped: @ghost.org (Kevin, Aileen, Peter Zimon), @networktocode.com, @cern.ch, @ufz.de, @google.com, @redhat.com, @candyboxmedia.com, @hautelook.com, @1g6.biz, @excaliburlabs.ca, @ie.u-ryukyu.ac.jp, @wevioo.com.
- Role account dropped: serbovets.translation@gmail.com.
- Typo domain dropped: gamil.com (Safwan Ljd).
- Name normalization: ALL-CAPS surnames title-cased ("LOUHICHI"→"Louhichi", "ANNERAUD"→"Anneraud", "DIDIER"→"Didier", "NORMAND"→"Normand", "JEANTET"→"Jeantet").
- Multi-email maintainers collapsed by keeping the personal email: Amine Louhichi (pm.me, not wevioo), Aileen Booker (gmail, not ghost.org), Peter Zimon (gmail, not ghost.org), Mark Otto (name dupe anyway).

## Next targets (unharvested)
- More Hugo themes: hugo-theme-hello-friend at --depth=300 (Aug 18b only used 200), jpanther/congo at --depth=300 (only 200 used — more forks likely).
- vjeantet/hugo-theme-casper at --depth=300 (rich pool).
- gethugothemes remaining live repos (verify with `git ls-remote` first — most are auth-gated/renamed per Aug 18b).
- theNewDynamic/* beyond ananke (gohugo-theme-styleguide is gone; check gohugo-site).
- Jekyll themes: mmistakes/so-simple-theme done; try chrisrhymes/* other repos, StartBootstrap/* mirrors.
- Astro themes: other than onwidget/astrowind (done).

## Insert path (current, working)
psycopg2 (system python3 2.9.12) via `host=/var/run/postgresql`, `INSERT ... RETURNING id` (id column has nextval DEFAULT), `setval` to MAX(id) before bulk insert to guard sequence drift under msv_relative swarm. Dedup: email-level first, then name-level (case-insensitive), both against DB AND within-batch (seen_email/seen_name sets).
