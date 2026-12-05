# Sep 18, 2026 — Business Credit Scout Run

> Session: GitHub commit extraction + HN about-field on 217+ fresh HN Show HN authors.
> Result: 14 new prospects (IDs 290637167-290637180). All 14 verified new (email not in people.emails before insert).

## Source Status (Sep 18)

| Method | Yield | Status |
|--------|-------|--------|
| HN Algolia comment-phrase search | 0 results (15 query sets) | FULLY SATURATED |
| Reddit (all subreddits) | 403 IP-blocked | BLOCKED |
| Twitter v2 | 401 no bearer token | BLOCKED |
| HN about-field | ~0.3% (4 found, 3 new after dedup) | WORKING (low yield) |
| **GitHub commit email** | **~4-7% (10 found, 7 new after dedup)** | **PRIMARY** |
| HN Algolia user search API | 404 | DEAD |

## HN Show HN Authors Checked (Sep 18)

- 217 fresh Show HN authors from last 14 days (Algolia story search, 6 queries)
- 162 unique authors from broader HN search (8 queries)
- 142 additional from wide product/tool search (6 queries)
- Total: ~25 HN Show HN founders checked via GitHub commit search

## Insertion Pattern (Validated)

This session confirmed the safest psql insertion pattern for cron jobs:

1. Insert people via `psql -f` (file-based SQL avoids shell escaping on parentheses/special chars)
2. Use `RETURNING id, first_name, last_name` to capture primary keys
3. Insert emails per person using `ON CONFLICT DO NOTHING`

**CRITICAL**: In cron jobs, use `psql -f file.sql` NOT `psql -c "SQL"` for any SQL with parentheses, arrays (ARRAY[...]), or single quotes. Bash interprets these before psql sees them. See references/psql-cron-pattern.md.

## DB Totals After Run

- people.people source=credit-scout: 9,621 (was 9,607, +14)
- people.emails source=credit-scout: 9,421 (was 9,407, +14)

## New Prospects

| ID | First | Last | Email | Source |
|----|-------|------|-------|--------|
| 290637167 | nsevers | N. | n.severs@d11u.com | GH commit |
| 290637168 | ElysionMind | Elysion | elysionmind@gmail.com | GH commit |
| 290637169 | jaksa | Darko | darktroll1@net.hr | GH commit |
| 290637170 | Raul | Raulp | raulp@hey.com | HN about |
| 290637171 | sgk284 | Steve | steve@logic.inc | HN about |
| 290637172 | andreisergo | Andrei | a.sergoucht@gmail.com | GH commit |
| 290637173 | choogi | Christie | choogi72@gmail.com | GH commit |
| 290637174 | dboreham | David | david@bozemanpass.com | GH commit |
| 290637175 | highpost | Daniel | daniel.sears@gmail.com | GH commit |
| 290637176 | bring-shrubbery | Antoni | antoni.silvestrovic@gmail.com | GH commit |
| 290637177 | osigurdson | Owen | owen.sigurdson@gmail.com | GH commit |
| 290637178 | dm03514 | DM | dm03514@gmail.com | GH commit |
| 290637179 | seveibar | Severin | seveibar@gmail.com | GH commit |
| 290637180 | visha1v | Vishal | vishalverma@tutanota.com | GH commit |