# Session Aug 27, 2026 (cron #2) — Fresh frontier repos

## Result
38 net-new prospects inserted (IDs 270044833–270044871), source='blog-scout',
tags=['blogger'], status='new'. 109 post-filter candidates, 61 email-dupes,
10 name-dupes.

## Repos harvested (all fresh this session — none in prior reference lists)
| Repo | Raw qualified |
|------|--------------|
| decaporg/decap-cms | 64 |
| apostrophecms/apostrophe | 1 (thin) |
| umputun/remark42 | 130 |
| utterance/utterances | 75 |
| usefathom/fathom | 81 |
| lumeland/lume | 150 |
| flarum/flarum | 132 |
| NodeBB/NodeBB | 150 |
| GetPublii/Publii | 382 (BIGGEST) |

## Clone FAILURES this session (auth-gated / renamed / moved)
- `tinacms/tina` -> wrong name; correct is `tinacms/tinacms`.
- `antora/antora` -> "could not read Username"; try again or skip.
- `pleroma/pleroma` -> moved off GitHub (self-hosted Gitea); skip.

## New company/institutional domains that slipped the filter (ADDED to filter-dedupe.py)
- pge.com (Pacific Gas & Electric)
- esstudio.nl (ES Studio)
- p-m.si (P-M, Slovenia)
- freeagent.com (FreeAgent)
- sinch.com (Sinch)
- ibm.com / linux.vnet.ibm.com (IBM LTC)

## Filter gaps seen this session (fixed in filter-dedupe.py)
- Nickname quotes in git author names: `Christopher "Chief" Najewicz` -> now
  clean_name strips `"..."` substrings.
- Single-char local-part placeholder: `_@feng.si` slipped through (local-part `_`).
  Note: still not explicitly rejected — add `^_+$` local-part guard to BAD_EMAIL
  if it recurs.

## Do NOT re-harvest (already mined this session)
decaporg/decap-cms, apostrophecms/apostrophe, umputun/remark42,
utterance/utterances, usefathom/fathom, lumeland/lume, flarum/flarum,
NodeBB/NodeBB, GetPublii/Publii.
