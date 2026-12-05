# General Scout — Sep 18 Fresh Category Podcast RSS

## Session Time
2026-09-18 ~06:35 CDT

## Script
/tmp/gs_fresh_cat.py — simplified podcast RSS script for fresh category runs.
Key differences from main script (general_scout_podcast_scrape_0821.py):
- 10 niches (not 40+), each from UNTRIED category
- Simpler guard stack (no credential stripping, basic person-name check)
- Per-row INSERT with WHERE NOT EXISTS (no batching)
- DB: successbrian/Succe55Brian!2026 at 100.118.53.47:5432/ecosystem_central

## Niches Used
dietitian nutritionist, audiologist speech pathologist, pharmacist independent,
physical therapist clinic owner, veterinary practice, dental hygienist,
farm farmer ranch, restaurant owner chef, livestock cattle rancher,
elementary school teacher

## Results
- Podcasts checked: 72
- Feeds with email: 51
- Personal emails: 6
- Rejected (business name): 11
- INSERTED: 3 (all show/podcast names — quality flagged)

## Quality Issues
3 leads are show names that passed person-name gate:
- "The Repose Ranch Podcast" <thereposeranchpodcast@gmail.com>
- "Farm Girl Life Podcast" <farmgirllifepodcast@gmail.com>
- "Red Hills Rancher" <banzaiwrx@gmail.com>

Ranch/Farm/Podcast not in BUSINESS_NAME_RE. Need PERSON-NAME gate requiring
at least one recognized first name or first+last pattern.
