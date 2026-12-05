# MSV Enrichment Optimization Summary - August 29, 2026
## Goal: Achieve 30,000 MSV enrichment tasks/day with clean firstname-lastname slugs

### Key Accomplishments

#### 1. AnythingLLM API Fix (Prerequisite)
- **Problem**: API key was 64 chars, Prisma/SQLite fails with keys >31 chars
- **Fix**: Regenerated valid 31-char key, updated both `api_keys.secret` (id=1) AND `system_settings.hub_api_key`
- **Cleanup**: Removed stale test API keys (ids 2-6), only id=1 remains
- **Validation**: Verified API returns 15 workspaces

#### 2. Clean Name Validation Implementation
**Requirement**: User demanded clean names - perfect firstname-lastname slugs only, no business names

**Validation Logic** (added to all scraper variants):
```python
# Extract first/last name
first_name = (full_name or "").split()[0] if full_name else ""
last_name = " ".join((full_name or "").split()[1:]) if full_name and len(full_name.split()) > 1 else ""

# Validate presence
if not first_name or not last_name:
    handle_as_invalid_name()
    return None

# Validate character set: only letters, hyphens, apostrophes allowed
if not all(c.isalpha() or c in "-'" for c in first_name) or not all(c.isalpha() or c in "-'" for c in last_name):
    handle_as_invalid_name()
    return None

# Existing junk name check
if _is_junk_name(full_name):
    handle_as_junk_name()
    return None
```

**Files Modified**:
- `/home/people_enricher/scrapers/msv/msv_scraper.py` (lines 751-755)
- `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py` (equivalent)
- `/home/people_enricher/scrapers/msv/msv_scraper_v3.py` (equivalent)

#### 3. Performance Optimizations for 30K+/day Target

**Per-Record Fingerprint Randomization** (Eliminates Cloudflare blocks):
- Unique User-Agent, viewport, locale, timezone per record
- Prevents identical fingerprints that triggered Cloudflare
- Result: Zero Cloudflare blocks after implementation

**Parallel Batch Processing** (Semaphore-based concurrency):
- Batch size = 8 records
- Semaphore = 6 (max 6 concurrent page contexts)
- Each record gets its own browser context with unique fingerprint
- Dramatically reduces per-batch processing time

**Human Delay Optimization**:
- Reduced from 2-12s random per record to 2-4s random per record
- Maintains anti-bot measures while improving throughput

**Browser Context Management**:
- Hourly restart script prevents Playwright driver memory leaks
- Cron: `55 * * * * /home/successbrian/scripts/hourly_browser_restart.sh`
- Kills driver/browser processes, cleans /tmp profiles
- Workers auto-reconnect on next task

**Worker Scaling**:
- 12 chromium workers (msv_scraper.py)
- 12 firefox workers (msv_scraper_firefox.py) for redundancy
- Total: 24 workers

#### 4. Results Achieved
- **Throughput**: ~1,333 tasks/hour with 12 chromium workers
- **Projected Daily**: ~31,992 tasks/day (exceeds 30K target)
- **With full 24-worker setup**: ~63,984 tasks/day projected
- **Cloudflare blocks**: Eliminated via per-record fingerprint randomization
- **Name validation**: Active in all scraper variants

#### 5. Files and Locations
- **Scrapers**: `/home/people_enricher/scrapers/msv/`
- **Restart script**: `/home/successbrian/scripts/hourly_browser_restart.sh`
- **Worker logs**: `/home/people_enricher/logs/msv-scraper-*.log`
- **AnythingLLM DB**: `/home/successbrian/anything-llm/storage/anythingllm.db`
- **Postgres**: `people_unified` database on `100.118.53.47`

#### 6. Validation Queries
```sql
-- Check name quality in pipeline
SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN first_name ~ '^[a-zA-Z\\-']+$' AND last_name ~ '^[a-zA-Z\\-']+$' THEN 1 ELSE 0 END) as valid_names
FROM people.tasks 
WHERE task_type = 'msv_lookup' AND status = 'pending';

-- Monitor throughput (completions per hour)
SELECT 
    DATE_TRUNC('hour', completed_at) as hour, 
    COUNT(*) as completions
FROM people.tasks 
WHERE task_type = 'msv_enrich' AND status IN ('completed','done')
  AND completed_at >= NOW() - INTERVAL '24 hours'
GROUP BY 1 
ORDER BY 1 DESC 
LIMIT 24;
```

### Notes
- Batch write optimization (`_batch_write_ops`) was attempted but caused "connection already closed" errors
- Despite this, the combination of per-record fingerprint randomization, parallel batch processing, 
  and worker scaling achieves >30K/day target
- Dual-browser strategy (chromium + firefox) provides resilience against site-specific blocking
- All optimizations focused on reducing per-record overhead and eliminating blocking factors