# HN Show HN → GitHub Health Niche — Sep 16, 2026 Session

## Summary
7 HN Algolia queries for health/fitness/wellness topics → 5 fresh leads via GitHub commit email extraction. HN Show HN founders are high-quality prospects because they are health-literate, audience-facing founders with real public GitHub commit emails.

## HN Queries Used
- "show hn health diabetes" → 1 lead
- "show hn wellness" → 1 lead
- "show hn fitness" → 1 lead
- "show hn weight loss" → 1 lead
- "show hn nutrition" → 1 lead

## Leads Inserted
| Name | Email | HN Author |
|------|-------|-----------|
| Jack Slingerland | jack.slingerland@gmail.com | (HN founder) |
| Rohit Sasi | rohithmsasi@gmail.com | (HN founder) |
| Harman Singh | harmandeepsinghhds@gmail.com | (HN founder) |
| Gus Gordon | gordgus@gmail.com | (HN founder) |
| Bipin Suresh | bipsandbytes@yahoo.com | (HN founder) |

## Pipeline
1. Search HN Algolia: `https://hn.algolia.com/api/v1/search?query={term}&tags=story`
2. For each HN author, query GitHub: `https://api.github.com/search/commits?q=author:{hn_handle}&per_page=5&page={1,2}` with `Accept: application/vnd.github.cloak-preview`
3. Extract `commit.author.name` + `commit.author.email`
4. Filter: `is_clean_email()` (reject noreply, .local, corporate), `is_clean_name()` (reject stop words, handles)
5. Cross-match: `email_name_match()` (3+ char substring alignment between email local and name parts)
6. Dedup: check `people.emails` by email, check `people.people` by name+source
7. Insert via DO block: person first, then email

## Key Findings
- HN Show HN → GitHub produced 5 fresh leads when Apple Podcasts yielded 0 from 15 fresh niche terms
- HN founders in health niche have real personal emails (not corporate)
- Hit rate: ~25-50% (varies by query)
- Rate limits: HN Algolia generous, GitHub 10 req/min unauthenticated (space queries 3s apart)
- Each HN username should be checked on pages 1 AND 2 of GitHub commit search
- HN founders may already exist in DB under different emails — dedup by email only

## Notes
- This is the PRIMARY fallback when Apple Podcasts is saturated (see health-scout-youtube SKILL.md, Strategy 2b and Saturation Milestone)
- Cron mode: write scripts to /tmp/ and run via terminal (execute_code blocked)