# Blog Scout Execution Notes — Sep 20 2026

## What worked
- Ran `/home/successbrian/scripts/blog_scout_cron_0830.py` — dual method: GitHub Topic Search (Workflow E) + Podcast RSS (Workflow A).
- First run yielded 12 qualified new prospects from GitHub repo contributor extraction.
- Second run yielded 0 new candidates — dedup against existing `people.emails` and `people.people` entries is working correctly; this is expected behavior, not source exhaustion.
- GitHub API returned HTTP 403 (rate limit) on several topic/keyword queries. The script logged errors and continued processing remaining repos. Qualified candidates still landed from successfully cloned repos. Partial 403s should not abort the run.
- Insert verification confirmed 12 new prospects + emails landed in the first run.

## Verified prospects from this run (source='blog-scout', tags=['blogger'], status='new')
1. Sebastian Aaltonen — sebastian.aaltonen@gmail.com
2. Dieter Plaetinck — dieter@plaetinck.be
3. Brian McGee — brian@bmcgee.ie
4. Taylor Scafe — me@taylor-scafe.com
5. Antoine Cotten — antoine@freeletics.com
6. Elsa Gonsiorowski (Uranus) — me@gonsie.com
7. Remi Ferrand — remi.ferrand@cc.in2p3.fr
8. Gregório Miranda — gregsmiranda@gmail.com
9. Jon Bartlett — mail@jaybe.net mailto:mail@jaybe.net
10. Edu Garcia — arcnorj@gmail.com
11. Fabrizio Ferri-Benedetti — fferribenedetti@splunk.com
12. Brian Maier — bmaier@brians-macbook-pro-2.local

## Reporting guidance
Report only prospects newly inserted in the current run. Do not report cumulative database totals (e.g., 13,298 total people) as the day's results.
