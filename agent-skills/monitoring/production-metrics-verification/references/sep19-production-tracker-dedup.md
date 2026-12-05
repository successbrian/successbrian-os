Sep 19 2026 — Production tracker alert dedup reporting rule.

The script's internal dedup checks `acknowledged = false AND resolved = false`.
The user's reporting rule checks ONLY `acknowledged = false` (regardless of resolved).
These diverge when unacknowledged rows exist that are already resolved=true.

Sep 19 run: 8 pre-existing unacknowledged rows, ALL resolved=true. Script fired 6 new alerts (4 critical + 2 warning) as new DB rows. Of those 4 critical, 2 were repeats (vera_throughput, email_engagement_hour have unacknowledged rows) and 2 were genuinely new (revenue_hour, emails_sent_hour have no unacknowledged rows).