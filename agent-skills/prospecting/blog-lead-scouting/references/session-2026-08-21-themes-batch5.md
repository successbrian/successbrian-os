# Session 2026-08-21 — Blog Starter/Theme Batch 5

## Repos scanned (7 selected, 6 cloned, 1 auth-gated)

| Repo | Depth | Result |
|------|-------|--------|
| panr/hugo-theme-terminal | 100 | 38 authors, rich personal-email pool (BEST this batch) |
| ijjk/notion-blog | 100 | 16 authors, mostly Vercel/devs w/ personal emails |
| theodorusclarence/ts-nextjs-tailwind-starter | 100 | 13 authors, end-user starter customization |
| gcushen/hugo-academic | 200 | 7 authors (thin — deprecated, redirects to HugoBlox) |
| gatsbyjs/gatsby-starter-blog | 100 | 1 author (single-maintainer — skip future) |
| gatsbyjs/gatsby-starter-default | 100 | 2 authors (single-maintainer + gatsbyjs bot — skip future) |
| ppoffice/hexo-theme-butterfly | 100 | **CLONE_FAIL — auth-gated "could not read Username"** (repo moved/renamed; jerryc127 is the maintained fork, already scanned). Skip permanently. |

**Yield:** 31 raw candidates after name/email filter → **15 net-new inserted** (0% dupe among net-new). DB IDs: 245358493–245358507.

## Filter gaps fixed this session

1. **`\bbot\b` added to BOT_NAME** — "GatsbyJS Bot" (gatsbyjs starter maintainer bot, core-team@gatsbyjs.com) slipped past the old `\[bot\]`-only pattern (which only catches `username[bot]`). Add word-boundary `bot` to catch "Name Bot" style accounts.
2. **`@gatsbyjs\.com` added to COMPANY_EMAIL** — GatsbyJS employee emails (e.g. Rodney Matambo) were leaking through.
3. **Caret/angle/backtick name artifacts** — git author name literally `^L^ King` (caret+L+caret, NOT a control char — verify with `xxd`, not `cat -A`, which renders both identically). Added `re.search(r"[\^~<>`]", n)` rejection to `is_bad_name`.
4. **Emoji in names** — "Ahmad Awais ⚡️" — added emoji/symbol-block strip to `clean_name` (`\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D`). Confirmed raw strings DO interpret `\x`/`\u`/`\U` escapes in Python 3.

## Notes

- Gatsby `*-starter-*` repos are single-maintainer (1-2 authors) — low yield, skip future batches. gcushen/hugo-academic is deprecated/redirected — thin history.
- panr/hugo-theme-terminal is a strong untapped Hugo theme (38 authors, ~0 overlap with prior Hugo theme harvests).
- The blog-STARTER category (tailwind-nextjs-starter-blog was 65) is worth continuing: next targets are more end-user blog starters (Next.js/Gatsby/Astro/Eleventy starters) rather than core SSG/CMS repos which are now saturated.
