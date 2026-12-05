# Sep 8, 2026 Crypto Scout Cycle #2 — Direct Clone on Pre-2017 High-Yield Repos

## Summary
- **Method**: Direct git clone (depth 100) on pre-2017 high-yield repos
- **Repos cloned**: vertcoin (24,057 authors), peercoin (845), namecoin (467), dash (3,647) + 8 others
- **Candidates**: 1,227 raw → 103 unique emails → 18 clean after full DB verification → **10 inserted**
- **Runtime**: ~2 minutes total (vs 15-20 min for legacy targeted cycle)
- **Result**: 10 prospects inserted (IDs 288824698–288824707)

## Key Observations
1. **Legacy targeted cycle script times out in cron**: `crypto_scout_targeted_cycle.py` exceeded 300s foreground timeout when run via execute_code. The mid-size repo Atom+.patch technique (DEFAULT per Sep 7) or direct clone on high-yield repos is required for cron/one-shot environments.

2. **Pre-2017 repos still yield**: vertcoin, peercoin, namecoin, dash — repos with commit history predating GitHub's "keep email private" default — continue to surface net-new prospects despite 2,740 existing crypto-scout records.

3. **Source-specific name collision check is critical**: Checking only against `source='crypto-scout'` (not all sources) preserved 18 clean candidates vs 0 with cross-source name check.

4. **Cross-source email dedup mandatory**: 2.5M+ emails in DB filtered ~98% of candidates; only targeted IN-list or full scan works.

5. **Direct clone bypasses API rate limits**: Zero GitHub API calls, immune to GITHUB_TOKEN exhaustion, works in cron without authentication.

## Inserted Prospects
| ID | Name | Email | Repo |
|----|------|-------|------|
| 288824698 | Samer Afach | info@afach.de | vertcoin |
| 288824699 | Jon Layton | me@jonl.io | vertcoin |
| 288824700 | James Chiang | james.chiangwu@gmail.com | vertcoin |
| 288824701 | Jonathan Leto | jonathan@leto.net | vertcoin |
| 288824702 | Felix Weis | mail@felixweis.com | vertcoin |
| 288824703 | Peter Wagner | puchu@gmx.at | vertcoin |
| 288824704 | Daniel McNally | mcnallydp@gmail.com | vertcoin |
| 288824705 | Vidar Holen | spam@vidarholen.net | vertcoin |
| 288824706 | Arvid Norberg | arvid@blockstream.io | vertcoin |
| 288824707 | Michael Goldstein | michael@bitstein.org | vertcoin |

## Verification
```sql
SELECT p.id, p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id=e.person_id 
WHERE p.id BETWEEN 288824698 AND 288824707 
AND p.source='crypto-scout' 
ORDER BY p.id;
```

## Operational Notes
- Pre-flight: `rm -rf /tmp/cs_fresh_targeted` + terminate idle PG connections
- Temp directory cleaned post-run
- All 10/10 verified via JOIN query
- Tags: `{crypto}`, status: `new`

## Context
This was the second crypto-scout run on Sep 8, 2026. The first run (documented in `sep8-2026-crypto-scout-cycle.md`) used tokenless direct clone + YouTube curl and inserted 10 leads (IDs 288769223–288769232). This run used the pre-2017 high-yield repo strategy and inserted 10 different leads, confirming the vertcoin/peercoin/namecoin/dash pool remains productive.