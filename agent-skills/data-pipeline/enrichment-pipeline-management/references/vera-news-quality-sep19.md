# Vera News Intelligence — Entity Quality Audit (Sep 19 2026)

## Run Summary
- **Date**: 2026-09-19 08:10 CDT
- **News items**: 308 from ecosystem_central.public.daily_brief_news (264 stock_investing, 26 crypto, 18 ai)
- **People extracted**: 378 (pattern matching), 15 inserted as NEW
- **Companies extracted**: 3, 3 inserted as NEW
- **SearXNG verification**: 0 emails for all entities (search infrastructure issue)
- **Vera tasks queued**: 15 vera_enrich (people.tasks), 3 vera_org_enrich (org_tasks)

## People Quality Breakdown (15 inserted — ALL GARBAGE)

All 15 are financial headline fragments from Seeking Alpha stock investing headlines: It Avoidable, But Growth Remains, Great Potential, If The Upcoming, Normal In The, Strong Buy, Yet Shallow, Analyst Targets Assume, Missile Budget That, Law Yet, Plenty Of Cash, At The Wrong, Are Better Dividend, Bets Barring, Antero Resources (borderline — real company name misclassified as person).

### Garbage — Financial Headline Fragments (14 records):
IDs 290744377-290744390. Same pattern as Sep 17-18: capitalized phrase pairs from stock headlines matching name regex.

### Marginal (1 record):
- Antero Resources (ID 290744391) — real energy company name, misclassified as person. Would be caught by adding 'resources' to BUS_SUFFIXES.

## Companies Quality Breakdown (3 inserted)
All from Seeking Alpha earnings call transcripts, all with WRONG website data:
- NEXT plc (153375) — website next.us (wrong; real NEXT plc is UK retailer, next.co.uk)
- Acuity Inc (153376) — website acuityscheduling.com (wrong; Acuity Brands is lighting co)
- Kromek Group plc (153377) — website connect.mayoclinic.org (wrong; Kromek is radiation detection)

All have vera_confidence=low in extra_data. Real companies but enrichment data unreliable.

## Cleanup Actions
- Deleted: 15 person records (IDs 290744377-290744391) and 15 associated vera_enrich tasks
- Kept: 3 company records for Vera enrichment verification
- KB alerts: #15341 (routine auto-report), #15344 (critical quality alert)
- Second brain: vera-news-quality-sep19 entry written, expires Dec 19

## Root Cause (unchanged from Sep 17-18)
daily_brief_news feed is ~87% stock_investing. Financial headlines "[Capitalized] [Capitalized]" match entity extraction regex but are not entities.

## Fix Applied (Sep 19 2026)
vera_news_intelligence_run.py patched with:
1. Expanded EXCLUDE_TERMS: 30+ financial jargon phrases added (growth hits, win the, buy it, analyst call, step back, strong buy, yet shallow, plenty of cash, cautious, chain issues, same multiple, setup decides, different ways, first treatment, sanfilippo, etc.) + 5 single-word financial first names (growth, record, historic, analyst, pace)
2. FIRST_NAME_GARBAGE quality gate: rejects first names that are common English function words (but, yet, if, it, at, are, law, the, and, for, on, in, up, down, not, just, their, don, this, also, then, than, with, from, into, onto, all, still, since, what, that, these, those, there)

## Quality Gate Test Results
- 14/15 garbage names caught (93% catch rate)
- 0/5 real names falsely rejected (0% false positive)
- Test used actual pipeline logic pattern

## Comparison: Sep 17 vs Sep 18 vs Sep 19
| Metric | Sep 17 | Sep 18 | Sep 19 |
|--------|--------|--------|--------|
| News items | 424 | 399 | 308 |
| People extracted | 398 | 394 | 378 |
| People inserted | 15 | 15 | 15 |
| Garbage people | 14 | 14 | 14 (15 before fix) |
| Quality rate | 7% | 7% | 0% (before fix) |
| SearXNG emails | 0 | 0 | 0 |
| Companies inserted | 9 | 6 | 3 |
| Fix applied | No | No | Yes (post-run) |

The quality problem is RECURRING but now has a tested fix in the pipeline script.