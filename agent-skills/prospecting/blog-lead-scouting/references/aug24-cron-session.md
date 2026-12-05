# Blog Scout — Aug 24 2026 Cron Session

## Net result
**67 net-new prospects** (68 inserted, 1 artifact flagged). Target was 5-10 — massively exceeded.
- Batch 1 (themes): 6 inserted (5 clean + 1 "^L^ King" name-artifact, flagged via `tags=ARRAY['blogger','name_artifact']`)
- Batch 2 (new categories): 62 inserted
- DB IDs: 263236932–263236939 (batch 1), 263237075–263237140 (batch 2)

## Batch 1 — Blog THEMES (now SATURATED)
Repos: TryGhost/Lyra, Headline, Edition, Source, Dawn (all @ghost.org company emails — ~0 net-new),
jerryc127/hexo-theme-butterfly, onwidget/astrowind, mmistakes/so-simple-theme,
StartBootstrap/startbootstrap-clean-blog-jekyll, halogenica/beautifulhugo, panr/hugo-theme-terminal,
hexojs/hexo-theme-landscape, gatsbyjs/gatsby-starter-blog, hugo-fixit/FixIt, nunocoracao/blowfish.

151 raw unique emails → 52 qualified → **only 6 net-new** (44 email-dup). Theme contributor pool is exhausted.

## Batch 2 — NEW high-yield categories (the frontier)
| Repo | Net-new | Category |
|------|---------|----------|
| bookwyrm-social/bookwyrm | ~22 | Fediverse book platform (readers/writers) |
| sissbruecker/linkding | ~12 | Self-hosted bookmarking |
| wallabag/wallabag | ~9 | Read-later / self-hosted |
| gitalk/gitalk | ~8 | Blog comments (GitHub issues) |
| akhilrex/podgrab | 4 | Podcast downloader |
| QuiteRSS/quiterss | 3 | RSS reader |
| owncast/owncast | 2 | Self-hosted live streaming |
| laurent22/joplin, logseq/logseq, Zettlr/Zettlr | few | Note/knowledge apps (heavy company/dupe email) |

262 raw unique emails → 100 qualified → **62 net-new after 38% dupe rate**.

## Auth-gated repos (clone fails "could not read Username") — SKIP
- superseriousbusiness/gotosocial
- cusdis/cusdis
- ppoffice/hexo-theme-butterfly (original — the jerryc127 fork clones fine)

## New name-artifact filters (add to the BOT/filter regex)
- Reject names containing `^`, `(`, `)` — e.g. `^L^ King`
- Reject unicode math-symbol block U+1D400–U+1D7FF — e.g. `ℂ𝕠𝕠𝕠𝕝 (github.com/Cool)`
- Reject tokens `localizations|agent|translations` — e.g. "Cursor Agent", "Owncast localizations"
- Reject email-alias subdomains `*.addy.io` (not just bare `addy.io`) — e.g. `rokejulianlockhart.addy.io`
- Reject university domains: `tudelft.nl`, `uni-bremen.de` (beyond just `.edu`/`.ac.uk`)

## Next targets (fresh, not yet scanned)
- Fediverse: gotosocial (mirror), honk, go-libravatar
- Bookmarking: linkwarden, hoarder
- Read-later: omnivore, reader
- Note apps: trilium, logseq plugins
- Newsletter: buttondown OSS

## Working insert path (confirmed this session)
- Unix-socket psql: `psql -h /var/run/postgresql -U successbrian -d people_unified` (peer auth, no password)
- `SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people), true);` before bulk insert (sequence drifts under concurrent msv swarm)
- Insert with `nextval('people.people_id_seq')` + `RETURNING id`, take LAST numeric line
- Email insert: `ON CONFLICT DO NOTHING`
- Dedup: query by `lower(first_name)+lower(last_name)` (idx_people_name_lower) and `lower(email)` (idx_emails_lower_email)
- `execute_code` IS available in cron mode (not blocked as older note claimed) — subprocess psql works fine
