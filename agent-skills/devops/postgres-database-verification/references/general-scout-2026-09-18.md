# General Scout Session — 2026-09-18

## Session Summary
Two scout methods: general-scout:podcast-rss (1,095 podcasts, 4 new leads) + general-scout:showhn-github-0919 (155 HN authors, 5 new leads) = **10 total new leads** in ecosystem_central.lead_scraper.oliabo_leads.

## Quality Summary
- 5/10 leads borderline: org/show-title names (Today FM, Impact Wealth, Grit Blueprint) + single-token HN names (Davedx, R_Singh, Tazo-Lezhava, Codybontecou)
- DB trigger guard_oliabo_leads_insert uses SELECT INTO + IS DISTINCT FROM, NOT NOT EXISTS — verify with pg_get_functiondef()
- Connection host pitfall: 100.118.53.47 auth-fails in some contexts, localhost works — use localhost in scripts
- 0 duplicate emails, 0 cross-join violations across both methods