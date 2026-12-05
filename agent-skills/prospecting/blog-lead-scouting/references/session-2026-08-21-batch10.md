# Session 2026-08-21 — batch10 (blog themes/starters)

## Repos scanned (depth=50)

| Repo | Result | Notes |
|------|--------|-------|
| onweru/compose | OK | Hugo theme, 50 commits |
| themefisher/kross-hugo | OK | Hugo theme, 52 commits |
| rhazdon/hugo-theme-hello-friend-ng | OK | Hugo theme, 264 commits at depth=50 (rich) |
| fuegowolf/cocoa-eh-hugo-theme | OK | Hugo theme, 50 commits |
| matcornic/hugo-theme-learn | OK | Hugo docs theme, 65 commits |
| fromtheoutfit/jekyll-theme | AUTH-GATED | "could not read Username" — skip permanently |

## Approach

Combined the 5 fresh clones with 8 prior un-inserted raw `.txt` extracts already sitting in
`/tmp/blogscout/` (astrowind, fluid, butterfly, sosimple, lyra, landscape, volantis,
tailwind-nextjs). Those `.txt` files were extracted Aug 20 but never fully filtered+inserted —
they held 198 net-new emails at raw stage. Applied a single combined filter pass:

- Drop `@users.noreply.github.com`, `[bot]`, weblate/renovate/dependabot/copilot
- Drop role-local emails (contact/info/admin/support/sales/team/hello/etc)
- Drop company/institution domains (vercel, shopify, epam, starlingbank, ncqa, meilleursagents,
  plus `.edu`/`.gov`/`.mil`/`.corp`/`.org` suffixes)
- Strip `[SSW]`-style company suffixes, surname-first comma names, emoji
- Keep accented Latin names intact (José, Raphaël, Mírian) — do NOT strip non-ASCII
- Reject single-letter initials, digit-containing tokens (handles), lowercase handle names
- Title-case all-lower/all-upper name tokens
- DB dedup by email AND by (first,last) name

## Result

12 net-new inserted (DB 246591544–246591555), source=blog-scout, tags={blogger}, status=new.

## Filter bug fixes this session (vs prior combined filter)

- `\.edu$`/`\.gov$` inside an `@(...)` regex group is wrong — it only matches `@.edu` at string
  end, not `@host.edu`. Use separate `@[^@]+\.(edu|gov|mil|corp)$` suffix regex instead.
- Do NOT use `re.sub(r'[^\x00-\x7F]+', '', name)` to strip "emoji" — it mangles accented names
  (José Álvarez -> "Jos lvarez"). Use a Unicode emoji/symbol range instead.
