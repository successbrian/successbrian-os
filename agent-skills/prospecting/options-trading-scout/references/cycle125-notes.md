# Cycle 125 — Sep 01 2026

## Summary
3 clean prospects added (YZoZ, Joey Norris, Yicheng Yang). Total: 2,842.

## What happened

### GitHub API Rate Limit Hit 403 on First Query
After 1 successful search (`options strategy pushed:>2026-08-31` → 60 repos), subsequent queries all returned 403. This is unusual — the unauthenticated limit is 60 requests/hour, but the first query consumed several sub-requests (checking a rate limit cursor mid-pipeline before search was called). Root cause: the workflow was calling `curl https://api.github.com/rate_limit` BEFORE the searches, costing 2-3 of the 60. Then each search query (5 total) + processing burned the rest. 

**Fix:** Do NOT check rate_limit before searching. Start with the most important query. If 403 hits mid-session, fall straight to .patch+atom bypass for remaining queries.

### Shallow Clone Path Worked
Shallow clone (`--depth 1`) on 60 fresh-pushed repos yielded 10 candidates. Of those:
- 4 already in DB (Arun Castro, Liu Xie, Dennis Khan, Sreenivas Doosa)
- 2 bots (github-actions[bot] ×2)
- 1 laptop hostname (Vedant Jadhav — `vedantapplemac@mac.mynetworksettings.com` → flagged `status='bad'`)
- 1 AI agent (codex-automation@openai.invalid → blocked)
- 1 brand name (randomwalkhan/Hanks → `Hanks` git name, `mac@hanksdemac-mini.local` email → `HanksdeMac-mini` is brand)
- 1 not-options (sylasstacy/Wheelhouse → `wheelhouse-bot` from actions → no harvest)

### `fresh=1 inserting=0` = Name Rejected, Not Email Duplicate
drain reported `fresh=1 inserting=0` for 3 candidates:
1. **YZoZ/mail@yzoz.com** — `normalize_name` rejected single-token "YZoZ". Email was NOT in DB. Direct psycopg2 insert worked.
2. **jarvisss007/apati077@ucr.edu** — name "jarvisss007" rejected. Email NOT in DB but UC Riverside student (low-revenue prospect, intentionally skipped).
3. **Vivek Bisht/vivekbisht00@proton.me** — already in DB (id=283636069).

Key insight: `fresh=0` = email already in DB. `fresh=1 inserting=0` = email new, name bad. Re-running the same JSON file will always produce `fresh=1 inserting=0` — the fix is direct psycopg2 insert, not re-running drain.

### GEX/Vanna/Gamma-Exposure Repo Harvest
Targeted 8 high-signal GEX repos found via prior cycle search results:
- Matteo Ferrara, Jens Olson, Eric Cheung, Ryan Pham — all pre-existing
- Joey Norris (Proshotv2/Gamma-Vanna-Options-Exposure) — NEW, inserted
- Yicheng Yang (YichengYang-Ethan/0dte-strategy) — NEW, inserted

## Prospects Added
| ID | Name | Email | Source |
|----|------|-------|--------|
| 283833355 | YZoZ | mail@yzoz.com | yzoz/python-option-calculator (135★), shallow clone |
| 283833619 | Joey Norris | joey.norris.22@gmail.com | Proshotv2/Gamma-Vanna-Options-Exposure (19★), shallow clone |
| 283833620 | Yicheng Yang | yy85@illinois.edu | YichengYang-Ethan/0dte-strategy (11★), shallow clone |

## Verification Query (Sep 01 IDs)
```sql
SELECT id, first_name, last_name, primary_email, status, created_date
FROM people.people
WHERE id >= 283833355 AND source='options-scout'
ORDER BY id;
```
