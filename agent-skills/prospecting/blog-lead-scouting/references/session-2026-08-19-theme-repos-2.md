# Session 2026-08-19 — Blog Theme Repos (Batch 2)

10 net-new prospects from 7 fresh theme repos.

## Repos scanned (yield = qualified contributors after bot/role/noreply filter)

| Repo | Qualified | Notes |
|------|-----------|-------|
| rhazdon/hugo-theme-hello-friend-ng | 32 | Richest — 109 raw. High personal-email rate |
| luizdepra/hugo-coder | 25 | 56 raw, strong gmail pool |
| panr/hugo-theme-terminal | 12 | 38 raw, all personal emails |
| pages-themes/cayman | 12 | 21 raw, but 4 @github.com corp dupes |
| mmistakes/so-simple-theme | 10 | 21 raw, good diversity |
| jekyll/minima | 5 | 21 raw, all gmail personal |
| g1eny0ung/hugo-theme-dream | 2 | Near-solo (Yue Yang + Andreas Deininger). DEPRIORITIZE |

## Result

- 98 total qualified → 36 net-new after dedupe.
- Dupe breakdown: 37 email-dupes (people.emails), 1 primary_email dupe, 61 name-dupes.
- Inserted 10 PERSONAL-tier (gmail/protonmail/gmx) prospects. DB IDs: 238367138–238367166.

## Deprioritization

- `g1eny0ung/hugo-theme-dream` — near-solo dev, skip future scans.

## Filter notes (unchanged from prior sessions)

- CORP domains (@github.com, @nvidia.com) were present in cayman + hello-friend-ng and were correctly excluded from insert.
- Multi-part names split first-word/last-words (e.g. "Elliott Sales de Andrade" → first "Elliott", last "Sales de Andrade").
