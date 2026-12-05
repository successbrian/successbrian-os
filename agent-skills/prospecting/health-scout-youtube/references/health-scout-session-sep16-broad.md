# Health Scout — Sep 16, 2026 (Broad Search Session)

## Context
Follow-up to the standard Sep 16 session (which found Jaclyn London, Amber Fischer, etc.). This session used extended/broad Apple Podcasts terms + GitHub to find additional leads targeting blood sugar, GLP-1, Ozempic, inflammation.

## Channel Performance

| Channel | Queries | Raw Leads | Validated | Inserted | Rate |
|---------|---------|-----------|-----------|----------|------|
| Apple Podcasts API | 34+ | ~60 | 13 | 6* | 0.17 good/query |
| GitHub API | 4 | ~15 | 2 | 0 | 0.0 |
| **Total** | **38** | **~75** | **15** | **6** | **0.16** |

*After deleting 4 garbage leads (Phill Double, Chirokei Intouch, So Jen, Aaron Kenton) and 1 existing lead (Erin Six already in standard Sep 16 session).

## Inserted Leads

| ID | Name | Email | Quality |
|----|------|-------|---------|
| 290631273 | Tatiana Tomich | tatiana.s.tomich@gmail.com | ✅ Name in email |
| 290631274 | Erin Six | erin@erinphillipsnutrition.com | ✅ First name match |
| 290631276 | John Pemberton | john@theglucoseneverlies.com | ✅ Name in domain |
| 290631278 | Stephanie Shaw | Stephanie@StephanieLynnShaw.com | ✅ Full name in email |
| 290631280 | Jackie Moravek | jackie@intermittentfastingfoodie.com | ✅ First name match |
| 290631281 | Ameet Aggarwal | ameetaggarwalnd@gmail.com | ✅ Name in email |

Plus Nell Bush (290631247) from earlier in session.

## Rejected (15+ garbage leads)

Brand/podcast names: Phill Double, Chirokei Intouch, So Jen, REAL WeightLoss, Women's, Mounjaro Man
Co-host/guest emails: Aaron Kenton (aaron@curaromana.com), Derek Baron (dremilyandrews@gmail.com — domain mismatch)
Institutional: .edu, .gov emails

## Key Findings

### Broad search trap
34+ broad terms → 0.17 good leads/query (vs 0.6 benchmark). **Rule:** Stop broad searches if <0.3 good/query. Use 27-term extended list, not random terms.

### Name↔email gate is critical
60%+ rejection rate from raw RSS leads. Must apply at curation time, not post-hoc.

### CRON DSN still broken in templates
Both `templates/health-scout-insert.py` and `templates/health-scout-run2.py` still use `host=/var/run/postgresql` (SKILL.md Pitfall #11). Workaround: manually use `-h 127.0.0.1` and `PGPASSWORD` env var. Templates need updating.
