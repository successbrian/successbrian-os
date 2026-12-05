# Session Aug 27, 2026 (cron #4) — SSG/CMS core sweep: pelican/hexo/kirby/joomla/mkdocs/drupal/bridgetown

## Result
159 net-new prospects inserted (IDs 270211533–270211691), source='blog-scout',
tags=['blogger'], status='new'. 183 flagged net-new pre-curation; 24 dropped by
hand (company/student/placeholder/dupe) via /tmp/blogscout/insert_curated.py.

## Repos harvested (all fresh this session)
| Repo | Depth | Authors | Note |
|------|-------|---------|------|
| getpelican/pelican | 300 | 332 | BIGGEST — Python SSG, rich contributor pool |
| getkirby/kirby | 300 | 96 | flat-file CMS |
| mkdocs/mkdocs | 300 | 83 | docs SSG |
| hexojs/hexo | 400 | 60 | SSG (thin-ish for its star count) |
| joomla/joomla-cms | 300 | 53 | CMS |
| bridgetownrb/bridgetown | 200 | 32 | Ruby SSG |
| drupal/drupal | 300 | 8 | THIN — drupal core uses patch-based commit workflow (small core committer group), not individual git contributors. DEPRIORITIZE. |

## Key insight
**drupal/drupal is a dead-end for git-log harvesting.** Only 8 authors at depth
300 — Drupal core's contribution model is patch-review based, commits land via a
small maintainer group. Skip drupal (and likely other patch-flow projects) going
forward; the yield is not worth the clone time.

## New company/institutional domains ADD to filter-dedupe.py COMPANY_EMAIL
(gymglish, greenbone, wearejust, wildfish, succont, infrabit, degoya, mrsenko,
uni-bremen, igalia, mozilla, canonical, scaleway, schneider-electric, flextype,
gnu, gnome, softwire) + foreign student suffixes `\.ac\.in$` and `\.ac\.uk$`.
These slipped the existing filter because they were never encountered before.

## Filter gaps seen this session (caught at hand-curation)
- Foreign student emails: `f20240223@goa.bits-pilani.ac.in`, `shauryan.kumar.ug24@nsut.ac.in`
  (`.ac.in` — NOT caught by `\.edu\b`). Added `\.ac\.in$|\.ac\.uk$`.
- Company domains never seen before: gymglish.com, greenbone.net, wearejust.com,
  wildfish.com, succont.de, infrabit.net, degoya.de, mrsenko.com, uni-bremen.de,
  igalia.com, mozilla.com, canonical.com, scaleway.com, schneider-electric.com,
  flextype.org, gnu.org, gnome.org, softwire.com.
- Placeholder local-parts: `github.com@raphael.dasgupta.ch`, `github@yapbreak.fr`
  (git-config catch-all). Matches DROP_LOCAL `^(github\.com|github)$`.
- Bad names: `Mr. Senko` (title-as-first-name), `Simon StJG` (artifact).
- Within-batch email dupes: `Jiachen YANG`/`Jiachen Yang` (farseerfc@gmail.com),
  `Stefan 'hr' Berder`/`Stefan hr Berder` (hr@bonz.org). insert_curated.py dedupes
  by lowercase email (first variant wins).

## Do NOT re-harvest (mined this session)
getpelican/pelican, getkirby/kirby, mkdocs/mkdocs, hexojs/hexo, joomla/joomla-cms,
bridgetownrb/bridgetown, drupal/drupal (skip — thin).

## Still-fresh frontier (not yet harvested, candidates for next session)
- cobalt-org/cobalt.rs (Rust SSG), rust-lang/mdBook (docs), middleman/middleman
  (Ruby SSG), getnikola/nikola already done Aug 26. wordpress/wordpress and
  next.js/nuxt (company-dominated, lower personal-email ratio but large pools).
