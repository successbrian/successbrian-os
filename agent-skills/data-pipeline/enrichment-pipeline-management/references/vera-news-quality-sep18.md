# Vera News Intelligence — Entity Quality Audit (Sep 18 2026)

## Run Summary
- **Date**: 2026-09-18 08:24 CDT
- **News items**: 399 from `ecosystem_central.public.daily_brief_news` (336 stock_investing, 47 crypto, 16 ai)
- **People extracted**: 394 (pattern matching), 15 inserted as NEW
- **Companies extracted**: 10, 6 inserted as NEW (4 duplicates rejected)
- **SearXNG verification**: 0 emails for all entities (search infrastructure issue)
- **Vera tasks queued**: 15 (vera_enrich, people.tasks), 0 org_tasks (already processed)

## People Quality Breakdown (15 inserted)

### Garbage — Financial Headline Fragments (14 records):
IDs 290676068–290676082 minus Revolutionary Guards. Patterns from Seeking Alpha stock investment headlines:
- "Same Multiple Now" (from "Microsoft and Alphabet Same Multiple Now So The Forward Setup Decides")
- "Setup Decides" (same article)
- "Cautious Festive Optimism" (India gold market article)
- "Pace The Frontier" (AI slowdown debate article)
- "What The" (same article fragment)
- "Slowdown Debate Means" (same article)
- "First Treatment" (FDA approval article)
- "Sanfilippo Syndrome Type" (same article)
- "Analyst Call" (Bengal Energy article)
- "Step Back" (MasterBrand downgrade article)
- "Keep Bad" (AI actors article)
- "Actors In Check" (same article)
- "Slicing The" (ETF market article)
- "Different Ways" (same article)

### Marginal (1 record):
- "Revolutionary Guards" (ID 290676068) — appears to be a military/organization name, not a person. Inserted under crypto category. No email. Could be an organization entity misclassified as a person.

## Companies Quality Breakdown (6 inserted)
### Real Companies (5):
- Dorian LPG Ltd (153369) — energy/LNG conference presentation
- BioVie Inc (153370) — pharma Phase 2 trial
- ATI Inc (153371) — materials testing conference
- FLEX LNG Ltd (153373) — LNG shipping
- Kenmare Resources plc (153374) — mineral Sands conference

### Garbage (1):
- "Benefits And Risks Of Leveraging Sandisk Corp" (153372) — article title, not a company

## Verification Results
- **people.people**: 15 news_discovery records confirmed (IDs 290676068–290676082)
- **people.organizations**: 6 news_discovery records confirmed (IDs 153369–153374)
- **people.tasks**: 15 vera_enrich pending confirmed (IDs 152739685–152739699)
- **people.org_tasks**: 6 entries, all status=done (pre-existing enrichment from Sep 8-17)
- **KB**: Script auto-post FAILED (schema mismatch). Manual KB entry posted separately.
- **Quality script**: NOT RUN (`scripts/verify-news-entity-quality.py` does not exist on disk)

## Root Cause (unchanged from Sep 17)
`daily_brief_news` feed is ~85% stock_investing. Financial headlines "[Capitalized] [Capitalized]" match entity extraction regex but are not entities. EXCLUDE_TERMS does not cover financial jargon. Pattern matching produces ~7.5 entities per article but the vast majority are garbage from financial headlines.

## Comparison: Sep 17 vs Sep 18
| Metric | Sep 17 | Sep 18 |
|--------|--------|--------|
| News items | 424 | 399 |
| People extracted | 398 | 394 |
| People inserted | 15 | 15 |
| Garbage people | 14 | 14 |
| Quality rate | 7% | 7% |
| SearXNG emails | 0 | 0 |
| Companies inserted | 9 | 6 |

The quality problem is systemic and unchanged. The pipeline runs cleanly (DB inserts, queue, idempotency all work) but produces no usable people entities from the current news feed composition.