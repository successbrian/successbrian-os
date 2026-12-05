# Auto-Fix Patterns — SBOS Autonomous Monitor

## Fix Patterns

### 1. Service Restart (Fastest Recovery)
**When to use**: Service unhealthy or stale
**Command**: `sudo systemctl restart <service>`
**Cooldown**: 30s between restarts per service
**Verification**: Check `systemctl is-active` + recent journalctl logs

```python
def restart_service(self, service: str) -> bool:
    result = self.run_cmd(["sudo", "systemctl", "restart", service])
    if result.returncode == 0:
        self.fixes_applied.append(f"Restarted {service}")
        return True
    return False
```

### 2. Reset Stuck Tasks (Prevents Queue Backup)
**When to use**: Tasks stuck in `processing` >10 min, or production critical
**SQL**:
```sql
UPDATE people.tasks t
SET status = 'pending', worker_id = NULL, assigned_to = NULL
WHERE t.task_type = 'verified_msv_enrich'
  AND t.status = 'processing'
  AND t.completed_at IS NULL
  AND t.created_at < NOW() - INTERVAL '10 minutes';
```
**Cooldown**: Runs once per monitor cycle per task type

### 3. Reseed Tasks (Ensures Pipeline Full)
**When to use**: No pending tasks, production degraded/critical, quality degraded
**Direct SQL** (adapted from verified_msv_scraper):
```sql
WITH candidates AS (
    SELECT p.id, p.first_name || ' ' || p.last_name AS full_name, ...
    FROM people.people p
    WHERE p.primary_email IS NULL
      AND p.first_name ~ '^[A-Z][a-z]+$'
      AND NOT EXISTS (SELECT 1 FROM people.tasks t WHERE t.person_id = p.id ...)
    LIMIT 100
)
INSERT INTO people.tasks (person_id, task_type, status, priority, notes, prompt_data, source_group)
SELECT c.id, 'verified_msv_enrich', 'pending', 5, c.full_name, jsonb_build_object(...), 'msv_scraper'
FROM candidates c
ON CONFLICT DO NOTHING;
```
**Cooldown**: Max once per cycle per task type

### 4. FreeLLMRouter Fallback (LLM Issues)
**When to use**: LLM calls failing, provider errors
**Mechanism**: FreeLLMRouter auto-fallback chains handle this automatically
```python
async with FreeLLMRouter() as router:
    response = await router.chat_with_fallback(messages, "nvidia/nemotron-3-ultra:free")
```
**Manual trigger**: Set env var to force provider: `PREFERRED_PROVIDER=groq`

## Fix Application Order

1. **Database critical** → Alert only (can't auto-fix)
2. **MSV production critical** → Reset stuck (both) → Reseed (both)
3. **MSV production degraded** → Reseed (both)
4. **Verified quality issues** → Reset stuck verified → Reseed verified
5. **Scraper unhealthy/stale** → Restart each affected service
6. **Chromium degraded** → Restart all chromium scrapers
7. **Stuck tasks** → Reset to pending (both types)
8. **No pending tasks** → Reseed (both types)

## Fix Cooldowns

| Fix Type | Cooldown |
|----------|----------|
| Service restart | 30s per service |
| Stuck task reset | Once per cycle |
| Task reseed | Once per cycle per type |
| Verified reseed | Once per cycle |
| Chromium reseed | Once per cycle |

## Fix Verification

After applying fix, verify on next cycle:
- Service restart → Check `systemctl is-active` + recent logs
- Stuck task reset → Check `pending` count increases
- Reseed → Check `pending` count increases by ~100
- Quality → Check profiles/search and error rate on next cycle

## Logging

All fixes logged to `altair.system_health_checks`:
```json
{
  "check_name": "msv_production",
  "status": "critical",
  "details": {
    "last_hour": 150,
    "threshold_critical": 200,
    "fixes_applied": ["Reset 23 stuck verified_msv_enrich tasks", "Reseeded 100 verified_msv_enrich tasks", "Reseeded 100 msv_enrich tasks"]
  },
  "created_at": "2026-08-23T15:00:00Z"
}
```