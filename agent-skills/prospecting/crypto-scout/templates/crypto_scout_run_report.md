# Crypto Scout Run Report Template

## Summary
- **Date**: [DATE] (cron job)
- **Script**: `crypto_scout_targeted_cycle.py`
- **Repos cloned**: [NUMBER]/60 (galacticcouncil 404)
- **Valid candidates**: [NUMBER]
- **Existing emails loaded**: [NUMBER]
- **After email dedup**: [NUMBER] ([NUMBER] dupes)
- **After intra-dedup**: [NUMBER]
- **Name collisions**: [NUMBER] ([PERCENTAGE]% collision rate)
- **Final candidates**: [NUMBER]
- **Leads inserted**: [NUMBER]/[NUMBER] verified
- **DB total (crypto-scout)**: [NUMBER]

## New Prospects (IDs [START_ID]–[END_ID])
|| # | Name | Email | Origin Repo (likely) |
||---|------|-------|---------------------|
|| 1 | [First Name] [Last Name] | [email] | [repo] |
|| 2 | [First Name] [Last Name] | [email] | [repo] |
|| 3 | [First Name] [Last Name] | [email] | [repo] |
|| 4 | [First Name] [Last Name] | [email] | [repo] |
|| 5 | [First Name] [Last Name] | [email] | [repo] |
|| 6 | [First Name] [Last Name] | [email] | [repo] |
|| 7 | [First Name] [Last Name] | [email] | [repo] |
|| 8 | [First Name] [Last Name] | [email] | [repo] |
|| 9 | [First Name] [Last Name] | [email] | [repo] |
|| 10 | [First Name] [Last Name] | [email] | [repo] |

## Key Observations
1. [Observation 1]
2. [Observation 2]
3. [Observation 3]
4. [Observation 4]

## Action Items for Next Cycle
- **Priority 1**: [Action item 1]
- **Priority 2**: [Action item 2]
- **Priority 3**: [Action item 3]

## Verification
All [NUMBER] inserts verified via independent JOIN query:
```sql
SELECT p.id, p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id=e.person_id 
WHERE p.id IN ([ID_LIST]);
```
All [NUMBER] returned matching records.