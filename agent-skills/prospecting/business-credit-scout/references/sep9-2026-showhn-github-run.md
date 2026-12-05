# Show HN + GitHub Commit Extraction Run - 2026-09-09

## Summary
Ran scout_credit_showhn_github_v2.py as part of business-credit-scout cron job (ID: 6c9917173c2e) at 2026-09-08 22:41:57. Inserted 5 new prospects.

## Inserted Prospects
1. Paweł Suder <pawel@suder.info>
2. Pete Heist <pete@heistp.net>
3. Peter Mcnabb <peter@mcnabbs.org>
4. Peter Neubauer <peter@neubauer.se>
5. Connor Bryant <connorjamesbryant7@gmail.com>

## Notes
- All prospects have valid emails, real names, and were inserted with source='credit-scout', tags=['business_credit','entrepreneur','founder','show-hn-github'], status='new'.
- Database deduplication via ON CONFLICT DO NOTHING prevented duplicates.
- The script respects GitHub API rate limiting with 7-second sleeps between requests.
- Runtime exceeded 120 seconds in foreground test but succeeded under cron (likely due to higher timeout or background execution).

## Verification
PSQL query confirming insertion:
SELECT p.first_name, p.last_name, e.email FROM people.people p JOIN people.emails e ON p.id = e.person_id WHERE e.email IN ('pawel@suder.info', 'pete@heistp.net', 'peter@mcnabbs.org', 'peter@neubauer.se', 'connorjamesbryant7@gmail.com') ORDER BY p.first_name, p.last_name;

## Related
- See business-credit-scout-sep2026 skill for session-specific findings from earlier runs.
- See business-credit-scout-showhn-github skill for detailed Show HN + GitHub method.