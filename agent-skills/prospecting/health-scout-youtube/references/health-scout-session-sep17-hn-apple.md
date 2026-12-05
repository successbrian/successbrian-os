# Health Scout Session — Sep 17, 2026 (HN + Apple Podcasts Extended)

## Summary
Attempted Reddit/Twitter/health forums (all confirmed blocked in cron mode). Ran Apple Podcasts extended terms + HN Show HN → GitHub commit extraction. **5 new clean leads inserted.**

## Channels Used
| Channel | Status | Yield |
|---------|--------|-------|
| Reddit | ❌ BLOCKED (login wall) | 0 |
| Twitter/X | ❌ BLOCKED (401) | 0 |
| Health Forums | ❌ BLOCKED (Cloudflare) | 0 |
| Apple Podcasts Extended | ✅ Working (partially saturated) | 1 new lead |
| HN Show HN → GitHub | ✅ Working (heavy 422 attrition) | 4 new leads |

## HN Show HN Results
Searched: `show hn health`, `show hn fitness`, `show hn wellness`, `show hn diabetes`, `show hn weight loss`
- ~14 unique HN authors extracted
- ~7 returned GitHub 422 (server-side rejection, not rate-limit)
- ~7 returned commit emails, but most were handles/fake names
- **Valid leads from HN**: Tommy Mulc, Tom Kinniburgh, Jeanpierre Lerouzic, Huseyin Zengin

## Apple Podcasts Extended Results
Searched 12 fresh terms beyond the saturated 27-term list:
- `functional medicine GLP-1`, `holistic GLP-1 weight loss`, `insulin resistance coach`, `metabolic health podcast`, `GLP-1 dietitian`, `weight loss coach`, `menopause metabolism`, `GLP-1 pharmacist`, `cgm continuous glucose monitor`, `berberine supplement`, `tirzepatide doctor`, `semaglutide results`
- **Valid lead**: Lyndsie Schlabach (lindyschlabach@gmail.com)

## Insertion Method That Worked
Used `psql -h 127.0.0.1 -U successbrian -d people_unified -f /tmp/insert_leads.sql` with a DO-block SQL file.
- **DO-block with `json_build_object()`** worked reliably
- **Python subprocess with f-string INSERT** FAILED: `invalid input syntax for type json` due to escaping issues
- **All 29 candidate inserts via Python subprocess failed**; switched to psql -f with DO-block

## Quality Issues Encountered
Several candidates had parsing artifacts:
- "Destination Doula" — "Doula" is a profession, not a surname
- "Rebekah TNDoula" — "TNDoula" is not a surname  
- "Iisc Arun" — "IISC" is institution acronym, not a first name
- "Fuel Sole Podcast" — brand/show name, not a person
- **Cleaned 7 bad inserts**, kept 5 valid leads

## Verified Leads Inserted
| Name | Email | Source |
|------|-------|--------|
| Tommy Mulc | tmulc@google.com | HN Show HN |
| Tom Kinniburgh | kinnth@gmail.com | HN Show HN |
| Jeanpierre Lerouzic | jeanpierre.lerouzic@padiracinnovation.org | HN Show HN |
| Huseyin Zengin | hzenginx@gmail.com | HN Show HN |
| Lyndsie Schlabach | lindyschlabach@gmail.com | Apple Podcasts Extended |

## Key Metrics
- Starting new leads (pre-session): 499
- Added this session: 5
- Total new leads: 504
- HN→GitHub yield: ~28% (4/14 authors) — degraded from ~44% documented Sep 17
- Apple Podcasts extended terms yield: ~0.08 leads/query (nearing stop threshold of 0.3)

## Notes for Future Sessions
- HN 422 attrition is severe: ~50% of authors return 422. Space queries 10s apart. After 2 consecutive 422s on a handle, skip it.
- Apple Podcasts extended terms (16-27) are now ~90% saturated. Fresh niche terms are almost useless.
- When writing SQL via Python subprocess, ALWAYS use `psql -f /tmp/file.sql` with a pre-written DO-block file. Never embed JSON in f-string SQL.
- `people.created_date` does NOT auto-populate. Verify inserts by `id > (SELECT MAX(id)-10 FROM people.people WHERE source='health-scout')`, NOT by created_date.