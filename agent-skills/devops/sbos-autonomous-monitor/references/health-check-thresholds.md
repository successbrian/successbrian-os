# Health Check Thresholds — SBOS Autonomous Monitor

## Rationale for Each Threshold

### msv_production: ≥400/hr healthy, <200/hr critical
- **Target**: 10,000 MSV completions/day
- **Per hour**: 10,000 ÷ 24 = 417/hr
- **Healthy buffer**: 400/hr = 96% of target (allows minor variance)
- **Critical floor**: 200/hr = 48% of target (clearly failing)

### verified_quality: ≥5 profiles/search, <30% error rate
- **Profiles/search**: Verified scraper finds 15-25 profiles/search normally. 5 = floor for "working but degraded"
- **Error rate**: 30% = high but recoverable. Above 30% = systemic issue (proxy down, Cloudflare blocking, etc.)

### scraper_health: 0 unhealthy, 0 stale (>15 min)
- **Stale threshold**: 15 minutes = 3x normal cycle time (scrapers cycle every ~5 min)
- Any scraper silent >15 min = likely crashed or stuck

### chromium_contribution: ≥10 tasks/hr
- Chromium is secondary to verified. 10/hr = minimal viable contribution
- If 0 = chromium completely broken

## Auto-Fix Decision Matrix

| Check Status | Action |
|--------------|--------|
| database = critical | Alert only (can't auto-fix DB) |
| free_llm_router = critical | Retry import on next cycle (transient import issues) |
| msv_production = critical | Reset stuck tasks (verified + chromium) + reseed both |
| msv_production = degraded | Reseed tasks (both types) |
| scraper_health: unhealthy services | Restart each unhealthy service |
| scraper_health: stale services | Restart each stale service |
| verified_quality: error_rate > 30% | Reset stuck verified tasks + reseed |
| verified_quality: profiles/search < 5 | Reset stuck verified tasks + reseed |
| chromium_contribution = degraded (0) | Restart all 20 chromium scrapers |
| stuck tasks >10 min | Reset to pending (both task types) |
| no pending tasks | Reseed 100 tasks per type |

## Fix Priorities
1. **Critical checks first** (database, msv_production critical)
2. **Stuck task reset** (prevents queue backup)
3. **Service restarts** (fastest recovery)
4. **Reseed** (slower, ensures pipeline full)

## Cooldowns
- Service restart: 30s between restarts per service
- Stuck task reset: runs once per monitor cycle
- Reseed: max once per cycle per task type