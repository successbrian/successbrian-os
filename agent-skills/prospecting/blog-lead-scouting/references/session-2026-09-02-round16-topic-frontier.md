# Session 2026-09-02 — Round 16: New Topic Frontier (personal-blog/notes/digital-garden/zine/essay)

## Result
- **19 net-new clean** inserted (IDs 287446307–287446325), source `blog-scout`,
  tags `['blogger']`, status `new`, `created_date=now()`, primary_email backfilled.
- blog-scout pool 12,417 → 12,436.

## Method
1. Re-ran discovery with NEW topics (`discover_fresh2.py`): `topic:personal-blog`,
   `topic:blogging-platform`, `topic:notes`, `topic:digital-garden`, `topic:zine`,
   `topic:essay`, `topic:personal-website`, `topic:indieweb` → **231 fresh repos**
   (stars<3000, sort=updated).
2. Cloned top ~45 personal-blog/notes/garden repos at depth 50 (`round16_clone.py`),
   scored to prefer `.github.io`/personal-site/notes/diary over themes/tools/MCP/CMS.
3. `filter-dedupe.py` (absolute path) → 26 candidates → 22 flagged net-new.
4. **Hand-curated** the 22 down to 19 (see below), then `round16_insert.py`.

## Hand-curation (in-batch dupes + junk the filter misses — same as Round 15 batch 3)
1. **Same-email name variant**: "Doğukan Mete Ürker" vs "Doğukan Ürker" (both
   `dogukanurker@icloud.com`) → kept the fuller name, dropped the short form.
2. **Handle-derived name + mismatched email**: "Al Harkan" (from username
   `alharkan7`) with THREE different commit emails (`ali.al81@ui.ac.id`,
   `dataisolv@gmail.com`, `raihankalla@gmail.com`) → DROPPED (identity too
   ambiguous; email_priority picked `raihankalla@gmail.com` which doesn't match
   the "Al Harkan" display name).
3. **Brand/org name**: "Offbeat Oddio" (`offbeatoddio@protonmail.com`, repo
   `OffbeatOddio/Offbeat-Oddio-Site`) → DROPPED (creator/brand handle, not a person).
4. **Own-domain company emails KEPT** when the owner commits to their personal
   site with it: `mike@bottlerocketgrowth.com` (Mike Cubberly / mikecubberly-site),
   `mail@ahmadalli.net`, `mail@noraworld.com`, `c@jia.je`, `aidan@timmo.dev`.

## New frontier topics (verified working, Sep 2)
`topic:personal-blog`, `topic:notes`, `topic:digital-garden`, `topic:zine`,
`topic:essay`, `topic:blogging-platform` surface HIGH-ICP personal blogs / digital
gardens / personal notes repos that `topic:blog`/`topic:personal-website` alone
had started to saturate. 19 net-new from 45 repos (~42% yield) — healthy.

## Next run
- `fresh_repos2.json` has ~155 uncloned after this round's 45. Continue rotation
  (the tail drifts into note-taking apps/tools/CMS — score personal blogs first,
  push `theme|starter|template|mcp|plugin|cms|awesome` to the back).
- When this pool saturates, next frontier: `topic:wiki`, `topic:commonplace-book`,
  `topic:second-brain`, `topic:microblog`, `topic:newsletter`.
