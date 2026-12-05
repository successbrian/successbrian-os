# Aug 26, 2026 — Depth-Refresh Frontier (cron session)

## Finding
Fresh blog-theme repos are now ~98% saturated. `--depth=400` refreshes of
previously-shallow-harvested CMS/SSG cores are the untapped frontier.

## Results this session

### Round 1 — fresh theme repos at `--depth=100` (SATURATED, skip)
8 repos, 100 qualified, **only 2 net-new**:
- jerryc127/hexo-theme-butterfly, TryGhost/Lyra, TryGhost/Headline,
  onwidget/astrowind, mmistakes/so-simple-theme,
  StartBootstrap/startbootstrap-clean-blog-jekyll, panr/hugo-theme-terminal,
  hexojs/hexo-theme-landscape

### Round 2 — depth=400 refreshes of shallow-harvested cores (GOLDMINE)
8 repos, 570 qualified, **302 net-new** inserted:
- neos/neos-development-collection (~130 net-new) — biggest, rich German pool
- craftcms/cms (~90 net-new)
- bolt/core (~35 net-new) — NOTE: correct org is `bolt` (repo `bolt/core`)
- typo3/typo3 (~28 net-new) — had 25 at depth=50, depth=400 added ~28 more
- joomla/joomla-cms (~17 net-new)
- django-cms/django-cms, hexojs/hexo, daattali/beautiful-jekyll (smaller)

## Rules to follow going forward
1. **Harvest every repo at `--depth=400` (or 800) directly.** The shallow
   50-100 commit window is already mined; untapped contributors live in deep history.
2. Depth refreshes >> fresh-but-saturated repos. Prefer `--depth=400` on
   previously-harvested cores over scanning new theme repos.

## Next targets
- `--depth=800` on neos, craftcms, typo3 (likely 2-3x more)
- `--depth=400` refresh of Umbraco, Contao, SilverStripe, October CMS, Statamic
- Joomla contrib modules (drupal-style: core commit model hides most contributors)

## Filtering pitfalls seen live
- `.local` / `anonaddy` / `.onmicrosoft` emails slip past naive filters — block them.
- `ø`-in-name dupes (Søren vs Soren Malling) slip past simple dedup — accent-fold
  names (NFKD strip combining) for the dedup key.
- Surname-first git author names: "Huber Christian" → Christian Huber,
  "Bout Valentin" → Valentin Bout.
- ALL-CAPS surname tokens (DANIEL, HUTEAU, MONIN, CHOMETTON) — title-case them.
- Name/email mismatch ("Paavo Limbo" / paavo.schmid@...): drop.
- `people.people.id` now HAS a default `nextval('people.people_id_seq')` (schema
  was fixed) — but explicit nextval + RETURNING id is still the safe path.
- psycopg2 (system python3 2.9.12) works cleanly for transactional bulk insert
  + RETURNING id. Concurrent MSV swarm causes sequence drift mid-session, so
  verify by JOINing emails to people rather than assuming contiguous IDs.
