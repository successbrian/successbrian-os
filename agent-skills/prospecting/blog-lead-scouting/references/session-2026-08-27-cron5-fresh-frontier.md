# Session Aug 27, 2026 (cron #5) — fresh-frontier sweep: Ghost/mdBook/cobalt/middleman/wordpress/nuxt/next.js

## Result
38 net-new prospects inserted (IDs 270236185–270236222), source='blog-scout',
tags=['blogger'], status='new'. 46 flagged net-new pre-curation; 8 dropped by hand
via /tmp/blogscout/insert_curated5.py (exact-match drop list, no regex).

## Repos harvested (all fresh this session)
| Repo | Depth | Authors | Note |
|------|-------|---------|------|
| rust-lang/mdBook | 200 | 138 | BIGGEST this session — docs SSG, rich personal-email pool |
| TryGhost/Ghost | 300 | 32 | blogging CMS; contributors split personal vs @ghost.org (company) |
| wordpress/wordpress | 200 | 24 | GitHub MIRROR — core dev is trac patch-review; thin, skip forever |
| vercel/next.js | 100 | 23 | company-dominated (Vercel), shallow depth, low personal ratio |
| nuxt/nuxt | 150 | 21 | company-dominated, low personal ratio |
| middleman/middleman | 200 | 17 | Ruby SSG, thin |
| cobalt-org/cobalt.rs | 200 | 11 | Rust SSG, very thin |

## Key insight — GitHub SSG/CMS core frontier is now ESSENTIALLY EXHAUSTED
After cron #1-#5 (Aug 26-27), every major SSG/CMS/blog-platform core has been
harvested at least once. Yields have fallen monotonically: 111 → ~190 → 159 → 38.
- `wordpress/wordpress` is a **mirror** (24 authors @ depth 200): core dev is
  trac patch-review, not individual git contributors. Skip forever (like drupal).
- `next.js`/`nuxt` are **company-dominated** as predicted — Vercel/NuxtLabs staff
  use company emails, personal-email ratio low even at shallow depth.
- `mdBook` (Rust docs) was the surprise — 138 authors, mostly personal emails.
  Docs-tooling repos (mdBook, Sphinx-done-Aug25) are a reliable secondary vein.

## New company/institutional domains ADD to filter-dedupe.py COMPANY_EMAIL
@google.com, @sap.com, @ghost.org, @tryghost.com, @opensuse.org. These slipped
this session and were caught at hand-review (mgeisler@google.com,
johannes.gloeckle@sap.com, hollowman@opensuse.org). Verified with regex probe:
match=True on company domains, NO-match on gmail.

## Filter gaps seen this session (caught at hand-curation)
- Junk/role local-parts on valid domains: `Ox0p54r36@t-online.de` (throwaway),
  `accounts@giorgioreale.xyz` (role), `info@orangecms.org` (role).
- Joke/pseudonym names: `Jvst Me` (git@jvst.me), `Hollow Man`.
- Single-letter last name: `Janik H.` (janik@aq0.de).
- Rune/non-Latin name: `지지 ᚠד Maslowski` (dropped by email).

## Next frontier (cron #6+) — beyond GitHub cores
The GitHub SSG/CMS core pool is dry. Remaining untapped directions:
- **Docs-tooling repos** (mdBook-style): docusaurus already done; consider
  `sphinx-doc/sphinx` (done Aug 25?), `mkdocs-material`, `readthedocs/readthedocs.org`.
- **Blog-adjacent SaaS/self-host tools**: newsletters (listmonk done, mailtrain done),
  comment systems (utterances/giscus/remark42 done), analytics (fathom done, plausible done).
  Remaining: `umami`, `matomo`, `goaccess`, `ghostfolio` (finance-blog adjacent).
- **dev.to / forums**: ~98% saturated, skip.
- Consider pivoting the cron prompt to a DIFFERENT niche source (e.g. newsletter
  directories, indie-blog "about/contact" pages, or RSS feed author scraping) rather
  than re-sweeping GitHub.
