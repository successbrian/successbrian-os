# Session 2026-08-24 — Blog Starter / Next.js / CMS retry harvest

## Result: 92 net-new from 7 fresh repos

Harvested 345 contributors (191 raw candidates after name/email filter) across 7 repos.
After quality filter + DB dedup (99 dupes) + hand-review drops, inserted **92 net-new**.
DB IDs: 263236192–263236283. source='blog-scout', tags={blogger}, status=new.
Total blog-scout people now 3,637.

## Repo yields (qualified candidates → net-new contribution)

| Repo | Qualified | Notes |
|------|-----------|-------|
| Automattic/_s | ~110 | WordPress underscores starter — huge pool (214 authors). Heavy @automattic.com density (dropped ~13). Still the dominant net-new source. |
| vercel/next.js | ~12 | Only 41 authors at --depth=200 (squashed/PR-merge history). Mixed but quality personal emails. |
| google/eleventy-high-performance-blog | ~14 | Google Eleventy starter, quality personal emails. |
| Thinkmill/keystatic | ~10 | Retry after Aug 21 rate-limit. Good personal emails (Thinkmill devs). |
| sveltia/sveltia-cms | ~4 | Retry after Aug 21 rate-limit. Thin. |
| chrismwilliams/astro-theme-cactus | ~3 | Astro theme variant. Thin. |
| ixartz/Next-JS-Landing-Page-Starter-Template | ~1 | Francois Theron only. Thin. |

## Filter gaps closed this session

- **@automattic.com is a company domain** — surfaced ~13 Automattic employees in _s.
  Added to filter-dedupe.py COMPANY_EMAIL. Also added @rtcamp.com, @alleyinteractive.com,
  @spryker.com, @senacor.com, @wiredot.com, @foxnet.fi (all surfaced in this harvest).
- **`.default` suffix hostname emails** — `andrewsaint@Andrews-iMac.default` slipped the
  hostname filter (BAD_EMAIL matches `.local`/`.lan`/`.home`/`-mbp.` but NOT `.default`).
  Add `\\.default$` to BAD_EMAIL hostname suffix list. Dropped at hand-review this session.
- **Quote artifact** `Luiz "Bills` (luizbills@pm.me) — name carries a stray `"`. Dropped.
- **Pseudonyms** "Nuclear Ape", "Mignon Style" — dropped. Recurring pattern: pseudonym +
  a real-looking gmail address. is_bad_name doesn't catch these; still hand-review.
- **Placeholder emails** authfailed@gmail.com, fake@fsylum.net — dropped. (authfailed
  already listed in filter-and-preverify-rules.md; fake@fsylum.net is new.)

## Notes

- vercel/next.js at --depth=200 yields only 41 authors (squash-merge history hides the
  contributor tail). Not worth deeper cloning; the real contributors are elsewhere.
- _s remains the standout WordPress starter but is ~50% overlapping with prior
  WordPress/WordPress + jetpack + wp-cli harvests (high name-dupe rate on WP people).
- sveltia/sveltia-cms and Thinkmill/keystatic both cloned clean this time (rate-limit
  had cleared since Aug 21).
