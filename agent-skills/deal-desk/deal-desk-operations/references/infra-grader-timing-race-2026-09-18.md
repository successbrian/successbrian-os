# Infra Grader Timing Race — Sep 18 2026

## Incident

`grade_infra_local.py` returned "Graded 0 items" at ~12:10 CDT despite 1 pending item in grading_queue (id 44014, listing 823115). Second run at ~12:11 graded it successfully.

## Evidence

| Time | Grade Infra Output | grading_queue pending |
|------|-------------------|----------------------|
| 12:10 | Graded 0 items | 1 |
| 12:11 | Graded 1 item (STEAL) | 0 |

## Graded Deal

- **Item**: Matched Pair Intel Xeon E5-2680 v2 2.8GHz 10-Core LGA2011 CPU SR1A6
- **Price**: $14.99
- **Market value**: $45.99 (SearXNG comp)
- **Discount**: 67.4% → STEAL tier
- **HW indicators matched**: Xeon, LGA2011
- **SearXNG**: Working (9 results for "xeon server")

## Related

- 381 unparsed infra_sourcing items in grading_queue (parsed=false) — waiting on infra_sourcing_engine
- infra_sourcing_engine running 1+ hour (PIDs 27959, 27978)
- 6-hour cron already set: `0 */6 * * *`
- pipeline_grader.py cron violates DB-only logging (>> /home/successbrian/logs/pipeline_grader_cron.log)
