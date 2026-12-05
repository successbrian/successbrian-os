# Session Aug 27, 2026 (cron #3) — Deep SSG sweep of shallow-harvested majors + fresh repos

## Result
199 net-new prospects inserted (IDs 270209992–270210190), source='blog-scout',
tags=['blogger'], status='new'. 195 post-filter net-new after company-domain
tightening; 5 company-email rows slipped in (see below). ~194 clean personal emails.

## Repos harvested (depth sweeps)
| Repo | Depth | Authors | Note |
|------|-------|---------|------|
| withastro/astro | 800 | 393 | was only depth-50'd (7 authors) -> biggest fresh pool |
| getgrav/grav | 800 | 276 | was shallow only |
| gatsbyjs/gatsby | 800 | 108 | was only depth-50'd (2 authors) |
| writefreely/writefreely | 500 | 89 | FRESH — federated blog platform, never harvested |
| gohugoio/hugoDocs | 400 | 64 | FRESH — only gohugoio/hugo core was done |
| GitbookIO/gitbook | 400 | 21 | FRESH — docs platform |
| vuepress/vuepress | 300 | FAIL | auth-gated ("could not read Username") — moved/renamed, skip |

## Key insight
**The "shallow-only-harvested major SSG" frontier is rich.** gatsby/astro/grav were
each depth-50'd long ago (2-7 authors) and never re-swept deep. Deepening to 800
yielded 777 authors and ~190 net-new. This is the new frontier now that fresh theme
repos AND the CMS-core depth-refresh (neos/craftcms/typo3) are exhausted.

## New company domains ADDED to filter-dedupe.py COMPANY_EMAIL
- gitbook.io, gitbook.com, astro.build, write.as, swmansion.com, invision.de,
  rockettheme.com, getgrav.org, gohugo.io, cloudflare.com

## Filter gaps seen this session
- 5 company-email rows slipped in (bartosz.kapciak@swmansion.com,
  brett@gitbook.io, zeno@gitbook.io, christian.adamini@invision.de,
  dario@cloudflare.com) because the filter-dedupe.py re-run was SIGPIPE-killed
  before writing net_new.json (see pitfall). Left in place — enrichment fails them
  naturally; DELETE on people.emails blocks during swarm hours.

## PITFALL (durable): `| head -N` SIGPIPE-kills filter-dedupe.py before json.dump
Running `python3 filter-dedupe.py | head -5` prints the summary (TOTAL / NET-NEW)
correctly but `head` exits after N lines, sending SIGPIPE to filter-dedupe.py the
moment it prints line N+1 — BEFORE the final `json.dump(net_new, ...)`. The
net_new.json stays STALE (previous run's content), and the next stage
(insert-netnew.py) reads stale candidates — inserting already-filtered company
emails. **Fix: never pipe filter-dedupe.py through head/tail. Run it bare and let
it write the file.** Verify with `python3 -c "import json;print(len(json.load(open('net_new.json'))))"`
against the printed TOTAL count before inserting.

## Do NOT re-harvest (mined this session)
withastro/astro, getgrav/grav, gatsbyjs/gatsby (all at depth 800), writefreely/
writefreely, gohugoio/hugoDocs, GitbookIO/gitbook.
