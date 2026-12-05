# Session 2026-08-28: enaqx/awesome-react Harvest (Cron #10 Frontier)

## Summary
- **Repo**: `enaqx/awesome-react` (curated list of React resources)
- **Clone depth**: 2000 (critical — 80-90% of contributor pool lives beyond depth 100)
- **Raw authors extracted**: 682
- **After filter-dedupe (name/email filters)**: 393 qualified
- **Net-new after DB dedupe**: **278 inserted**
- **Total blog-scout pool**: 7,391 → 7,679 (+288)

## Key Confirmation
Depth 2000 on curated-list repos continues to be the single biggest yield lever. enaqx/awesome-react at depth 2000 yielded 682 authors vs the skill's prior finding that depth 100 captures only ~10-15% of the pool.

## Company Email Leakage (Add to COMPANY_EMAIL in filter-dedupe.py)
The following domains slipped through the COMPANY_EMAIL regex and were inserted. Add these patterns:

```regex
@adobe\.com|@jetbrains\.com|@palantir\.com|@kbrwadventure\.com|
@silensoft\.com|@bam\.tech|@lethalwebapps\.com|@designorant\.com|
@webkadabra\.com|@multunus\.com|@workbenchteam\.com
```

## Name Parsing Artifacts Observed
Some git author names need handling in `clean_name` / `split_name`:
- `"Kenny Dits @kenny_dee"` — handle + social tag in name field
- `"Джон, просто Джон"` — Cyrillic, comma-separated descriptor
- `"Zhang Kai Yu"` — Chinese name order (surname first)
- `"The Mini John"` — descriptor-like but passes filters

## DB Schema Note
`people.people.created_date` has **no DEFAULT**. All 278 inserts had NULL `created_date`. Fixed with:
```sql
UPDATE people.people SET created_date = now() WHERE source='blog-scout' AND created_date IS NULL;
```
Recommend adding `DEFAULT now()` to the column or setting it in the INSERT.

## Other Cron #10 Repos Status
| Repo | Status | Notes |
|------|--------|-------|
| `enaqx/awesome-react` | ✅ DONE | 278 net-new |
| `vuejs/awesome-vue` | ⏱️ TIMEOUT | Clone timed out at 180s (large repo). Retry with depth 1000 first pass. |
| `d3/d3` | ⏳ PENDING | Not yet attempted. |
| `sindresorhus/awesome-python` | 🔒 AUTH-GATED | `git ls-remote` OK but `git clone` fails with "could not read Username". |
| `sindresorhus/awesome-react*` family | 🔒 AUTH-GATED | All 3 confirmed unreachable via clone (cron #9 finding). |

## Commands Used
```bash
# Clone at depth 2000
git clone --quiet --depth=2000 https://github.com/enaqx/awesome-react.git /tmp/blogscout/enaqx__awesome-react

# Extract authors
git -C /tmp/blogscout/enaqx__awesome-react log --format='%an|%ae' | sort -u

# Filter + dedupe (uses filter-dedupe.py from skill)
python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts/filter-dedupe.py

# Insert via psycopg2 (parameterized, not shell SQL)
python3 -c "import psycopg2, psycopg2.extras, json; ..."  # See session transcript
```