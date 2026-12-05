# Production Reaction Engine Operational Insights - Sep 4 2026

## Alert Processing Logic
The production reaction engine ONLY processes unacknowledged alerts:
- SQL condition: `WHERE resolved = false AND acknowledged = false`
- Acknowledged but unresolved alerts are ignored by the automatic engine
- This prevents alert storms while requiring manual investigation of persistent issues

## Manual Fix Options
Available via `python3 production_reactions.py --fix-*`:
- `--fix-msv`: Restart MSV scraper and enrichment workers
  - Observed effect: Restarted 28 msv_scraper.py processes + 3 msv_enrich workers
  - Result: MSV throughput improved from critical levels (300-500 range) to 151/hr (target 400/hr)
  
- `--fix-vera`: Restart Vera enrichment worker
  - Observed effect: Worker restarted but no pending vera_enrich tasks in queue
  - Interpretation: Worker exits gracefully when queue is empty (not a failure)
  
- `--fix-revenue`: Diagnose revenue pipeline
  - Observed output:
    - Deal pipeline: SCRAPPED: 5046, GRADED: 2504, DISCOVERED: 5
    - Flip pipeline deals: 297 deals, $42,167 profit potential  
    - Velocity events (7d): 0 events, $0 revenue
  - Interpretation: Deal sourcing and grading working, but conversion to revenue stalled
  
- `--fix-oliabo`: Check Oliabo scraper status
  - Observed output: 199 pipeline entries created in last hour (oliabo_influencer | never_approached)
  - Interpretation: Scraping working, but leads need enrichment to generate emails
  
- `--fix-holehe`: Restart Holehe email checker
  - Typically resolves temporary email validation bottlenecks

## Common Failure Patterns (Sep 4 2026)

### oliabo_fresno Email Exhaustion
- Root cause: Person-level dedup in email_engagement_processor.py
- All 3,726 valid emails in oliabo_fresno suspect list already sent to
- Solution: Enrich new leads from oliabo_influencer pipeline (35K+ prospects) to generate fresh valid emails
- Verification query: 
  ```sql
  SELECT count(*) FROM people.emails e 
  JOIN people.pipelines pl ON e.person_id = pl.person_id 
  WHERE pl.pipeline = 'oliabo_fresno' AND pl.status = 'suspect' 
    AND e.holehe_status = 'valid' 
    AND e.validation_status NOT IN ('dead_domain', 'invalid', 'junk')
  ```
  Returns 3,726 (exhausted)

### DeepSeek Balance Critical
- Balance: $1.39 (critical)
- Burn rate: ~$7.5/hr 
- Requires manual top-up at platform.deepseek.com/account
- CloudFront blocks automated balance checks

### System Resource Trends
- Disk: Improved from 73% to 60% free (484G available)
- Load: Increased from 19.63 to 49.69
- /tmp directory: ~129G unaccounted - investigate cleanup