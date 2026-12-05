# Blog Scout — Themes Batch 6 (Aug 21, 2026)

## Result
39 net-new prospects inserted (DB IDs 245600206–245600244). All real name + personal/domain email.

## Repos harvested (8, all cloned clean, no auth-gates)
| Repo | Raw authors | Notes |
|------|-------------|-------|
| daattali/beautiful-jekyll | 36 | Jekyll theme, rich personal-email pool |
| academicpages/academicpages.github.io | 50 | Academic Jekyll theme — many .edu/institutional emails filtered |
| zzossig/hugo-theme-zzo | 25 | Hugo theme (Choi Sung Hwan = owner zzossig@gmail.com) |
| olOwOlo/hugo-theme-even | 40 | Hugo theme |
| xiaoheiAh/hugo-theme-pure | 23 | Hugo theme (owner xiaohei.zyx@gmail.com, 3 name variants) |
| litten/hexo-theme-yilia | 19 | Hexo theme |
| blinkfox/hexo-theme-matery | 50 | Hexo theme |
| TryGhost/Headline | 9 | Ghost theme (thin — mostly Ghost team + dupes) |

## Funnel
- 252 raw unique authors → 77 after name/email filter → 50 net-new (DB-deduped) → 39 after final curation.

## Curation drops (institutional/company/platform emails)
adrian.auer@dfki.de (DFKI), laurence.stant@diamond.ac.uk (.ac.uk), kempfm@net.in.tum.de (TU Munich),
mbrukman@google.com, nathan.painchaud@insa-lyon.fr, ssbarnea@redhat.com, szpak@users.sourceforge.net,
qiuhd17p@anonaddy.me (anonaddy forwarding). Junk git name: "Nico is LOST".

## Pitfall: within-batch email dedupe
`xiaohei.zyx@gmail.com` appeared under 3 name variants (Zhao XiaoHei / Zhao YunXiang / YunXiang Zhao) — all
the same person (repo owner). filter.py only dedupes against the DB, NOT within the batch. The emails table
unique index is (person_id, email), so three distinct people could share one email. Insert script must
dedupe by lower(email) within the batch before inserting. Kept "YunXiang Zhao" (correct western order).

## Next targets (not yet scanned)
Ghost themes: TryGhost/Journal, TryGhost/Source, TryGhost/Ruby (Dawn/Source/Ruby dirs already in /tmp/blogscout
from an earlier session — check before re-cloning). Hexo: hexo-theme-cactus, hexo-theme-stellar, hexo-theme-async.
Hugo: hugo-theme-console, hugo-theme-dream, hugo-theme-loveit. Jekyll: jekyll-theme-cayman, jekyll-theme-midnight.
Astro: astro-theme-cactus (chimame), astro-min (nicdun).
