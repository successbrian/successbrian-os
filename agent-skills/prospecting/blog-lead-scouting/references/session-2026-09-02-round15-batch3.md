# Session 2026-09-02 — Fresh Personal-Blog Repo Harvest, Batch 3 (Round 15c)

## Result
- **9 net-new clean** inserted (IDs 287113709–287113717), source `blog-scout`,
  tags `['blogger']`, status `new`, `created_date=now()`.
- `primary_email` backfilled correctly this run (custom insert script did a
  per-prospect committed UPDATE — the insert-netnew.py in-script backfill is
  still the known-broken no-op).

## Method
Continued `fresh_repos.json` rotation (127 uncloned after rounds 14 + batch 2).
Wrote `round15_batch3_clone.py`: scored uncloned repos (personal blogs first),
took next 40, cloned at depth 50 (`.github.io`/portfolio/blog) or 100 (others),
39 OK + 1 timeout (`TedTschopp/tedt.org` — add to skip-list). Extracted
`git log --format=%an|%ae` → `raw_authors.txt` → ran skill's `filter-dedupe.py`
(absolute path) → 43 candidates → 15 flagged net-new.

## Net-new inserted (9, after hand-curation of the 15)
| ID | Name | Email | Repo |
|----|------|-------|------|
| 287113709 | Ammar Hassan | homesuper7@gmail.com | vroslmend/portfolio-v2 |
| 287113710 | Antonio Rodríguez Martínez | antoniwan@icloud.com | antoniwan/notes |
| 287113711 | Blandine Jarysta | blandine.jarysta@gmail.com | zenika-dev/thezaurus-v2 |
| 287113712 | GyuHyun Jeon | jgh10070@naver.com | wjsrbgus04/tech-blogyu |
| 287113713 | Igor Kulman | igor@kulman.sk | igorkulman/coding-journal |
| 287113714 | Jean-Phi Baconnais | jeanphilippe.baconnais@gmail.com | zenika-dev/thezaurus-v2 |
| 287113715 | Max Shen | m4xshen@gmail.com | m4xshen/m4xshen.com |
| 287113716 | Monique Oliveira | lccro@msn.com | moniquelive/monique.dev |
| 287113717 | Mircea-Pavel Anton | contact@mirceanton.com | mirceanton/mirceanton.com |

## NEW PITFALL — in-batch duplicates slip filter-dedupe.py (hand-curate required)
`filter-dedupe.py` dedupes only against the DB and collapses by EXACT name
string. It does NOT catch these within-batch dupes/junk, all of which appeared
this run:
1. **Accent-variant names** — "Antonio Rodriguez Martinez" vs "Antonio
   Rodríguez Martínez" (same person `antoniwan`, two emails) → would insert 2 rows.
2. **Same-email different-name** — "Cyber Oliveira" and "Monique Oliveira" both
   `lccro@msn.com` (one is a bot/alt git author name) → 2 rows sharing an email.
3. **All-caps last-name variant** — "Mircea-Pavel ANTON" vs "Mircea-Pavel Anton"
   (same `contact@mirceanton.com`) → 2 rows. (`is_bad_name` only rejects WHOLE-name
   all-caps, not a single all-caps token.)
4. **Company emails NOT in COMPANY_EMAIL_DOMAINS** — `maxime.mainguet@zenika.com`
   (Zenika consulting) and `ahmed.hadjtaieb-ext@numspot.com` (Numspot cloud,
   `-ext` = external contractor). Both slipped the filter.
5. **Brand/org name** — "Pixobots Infotech" (`mssolutionpl@gmail.com`).

**Fix (hand-curate net_new.json before insert):** after filter-dedupe, collapse
by (a) lowercased+unaccented name key and (b) email — keep exactly one row per
person, drop role/`contact@`-style brand names, and add `@zenika.com`,
`@numspot.com` to COMPANY_EMAIL_DOMAINS. Reject `-ext@` suffix (contractor addr).

## Next run
- `fresh_repos.json` now ~87 uncloned (127 − 40). Continue rotation.
- Tail of fresh_repos.json drifts into newsletters/tools/themes (lower ICP) —
  re-run `discover_fresh.py` with new topics: `topic:personal-blog`,
  `topic:blogging-platform`, `topic:notes`, `topic:digital-garden`,
  `topic:zine`, `topic:essay`.
