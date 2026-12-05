# Sep 7, 2026 Crypto Scout Cron Cycle — Batch 2

## Results
**Leads inserted: 7** (meets 5–10 minimum)
- Batch 1: 3 prospects (Guy Morita, Boris Smus, Charles Hill)
- Batch 2: 4 prospects (Weiliang Li, Yuanhai He, Yondon Fu, Luis Ramos)
- 1 junk row cascade-deleted: ID 288763680 (`Herr Seppia` — German honorific bypassed junk filter)

## Repos Scanned
- Batch 1: 12 repos via GitHub Search API (`stars:10..100` + language filters)
- Batch 2: 15 repos via GitHub Search API (`stars:10..100` + language filters)
- Total: 27 repos, zero git clones required

## Raw Candidate Flow
- Raw candidates: 96 (26 batch 1 + 70 batch 2)
- After intra-set dedup: 14
- After DB email dedup: 10
- After name collision: 8
- Final selected: 7 (1 removed post-insert for junk)

## Final 7 Prospects
| ID | Name | Email | Repo |
|----|------|-------|------|
| 288763633 | Guy Morita | guymorita@gmail.com | github commit |
| 288763634 | Boris Smus | boris@smus.com | github commit |
| 288763635 | Charles Hill | chill@degreesofzero.com | github commit |
| 288763681 | Weiliang Li | to.be.impressive@gmail.com | github commit |
| 288763682 | Yuanhai He | i@bestmike007.com | github commit |
| 288763683 | Yondon Fu | yondon.fu@gmail.com | github commit |
| 288763684 | Luis Ramos | feram99ag@gmail.com | github commit |

## Quality Actions
- **Cascade-deleted ID 288763680** (`Herr Seppia <seppia@dusk.network>`): first name `Herr` is a German honorific title that bypassed the English-only `JUNK_TOKENS` filter. Deletion order: `people.tasks` → `people.emails` → `people.people`.

## Key Observations
1. Mid-size repo Atom+.patch remains the DEFAULT technique — zero clones, ~15s per repo, no rate-limit impact
2. Legacy 60-repo clone pool is fully saturated (0% net-new yield)
3. Two-batch approach (12 + 15 repos) produced 7 clean inserts in ~2.5 minutes total
4. German honorifics (`herr`, `frau`, `fräulein`) need to be added to `JUNK_TOKENS` in `parse_author_name`
5. Reddit/Twitter/YouTube remain blocked or low-yield; not attempted per skill guidance

## Verification
All 7 prospects verified via JOIN query:
```sql
SELECT p.id, p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id=e.person_id 
WHERE p.id IN (288763633,288763634,288763635,288763681,288763682,288763683,288763684);
```
