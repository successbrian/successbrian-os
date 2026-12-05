# Session 2026-08-24 — WordPress Starter Theme / SSG Starter Harvest

## Result: 12 net-new from 6 fresh repos

Harvested 191 contributors (89 personal emails) across 6 untapped repos. After quality filters + DB dedup (36 dupes), inserted 12 net-new. DB IDs: 263171484–263171495.

## Repo yields

| Repo | Yield | Notes |
|------|-------|-------|
| Automattic/_s | GOLDMINE (~70 personal emails) | WordPress underscores starter theme — huge pool, BUT ~50% overlap with prior WordPress/WordPress + jetpack + wp-cli harvests. Expect high dupe on any WP-adjacent repo. |
| 11ty/eleventy-base-blog | HIGH (15 personal) | Zach Leatherman, Peter deHaan, David A. Kennedy, Mathias Bynens were dupes. Still 11 net-new. |
| onwidget/astrowind | MEDIUM (4) | Clean personal emails. |
| ixartz/Next-js-Blog-Boilerplate | LOW (1) | Ivan Skodje only. Thin contributor pool. |
| jerryc127/hexo-theme-butterfly | LOW (2) | Jerry Wong (theme author) + Dylan Lin. |
| mmistakes/so-simple-theme | LOW (2) | Michael Rose dupe, Mike Chelen net-new. |

## Filter gap discovered

Naive filters passed several artifacts that needed manual cleanup:
- `Luiz "Bills` — git author name with quote artifact
- `sarah ✈ semark` — emoji/airplane character in name
- `Syntactic Sour`, `Nuclear Ape` — pseudonyms (not real names)
- `P. Douglas Reeder` — first name is a single letter + period
- `carl alberto` — all-lowercase first name

**New filter rules to add:** reject first_name that is a single char + period; reject names containing quotes, emoji, or non-alpha surnames; reject all-lowercase first names; reject pseudonym surname tokens.

## Next targets

- `Automattic/_s` at --depth=400 (only scratched surface at 200 — the WP contributor pool is enormous but heavily overlapping; low marginal yield expected)
- More blog STARTERS (not themes): `ixartz/Next-JS-Landing-Page-Starter-Template`, `vercel/next.js` examples/blog-starter
- More Astro themes: `onwidget/astrowind` done, try `chrisda/astro-cactus` variants
- Eleventy starters: `11ty/eleventy-base-blog` done, try `decaporg` / `eleventy-high-performance-blog`
