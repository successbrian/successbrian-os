# Outbox Priority Inflation — meghan-alpha Case (2026-09-01)

## Symptom
At the :30 hourly ecosystem check, outbox volume analysis showed meghan-alpha inserting **8,595 messages in 24h** (≈1 per 60s cycle). All messages were empty "no intel this cycle" status dumps with no actionable content.

## Detection
```sql
-- Volume by agent
SELECT agent, COUNT(*) as cnt, MAX(created_at) as latest
FROM public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent ORDER BY cnt DESC;

-- Priority distribution
SELECT priority, COUNT(*) FROM public.successbrian_outbox
WHERE agent = 'meghan-alpha' GROUP BY priority ORDER BY priority DESC;
-- Result: priority=50 (26,591 rows), priority=2 (13,298 rows)

-- Recent 5-minute rate
SELECT COUNT(*) FROM public.successbrian_outbox
WHERE agent = 'meghan-alpha' AND created_at > NOW() - INTERVAL '5 minutes';
-- Result: 30 (expected ~1-2 for normal heartbeat)
```

## Root Cause
meghan-alpha was inserting with `priority=50` instead of the DB default `2`. The default constraint was being overridden at INSERT time. This did not break delivery (successbrian-svc still delivered them), but it:
- Clogged the Redis outbox queue with high-priority noise
- Wasted successbrian-svc processing cycles on empty cycles
- Starved real priority=1/2 signals

## Fix Applied
Installed a PostgreSQL trigger that clamps all INSERT priority values to the 1-3 range:

```sql
CREATE OR REPLACE FUNCTION clamp_outbox_priority()
RETURNS TRIGGER AS $$
BEGIN
  IF NEW.priority IS NULL OR NEW.priority < 1 OR NEW.priority > 3 THEN
    NEW.priority := 2;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS clamp_outbox_priority_trigger ON public.successbrian_outbox;
CREATE TRIGGER clamp_outbox_priority_trigger
  BEFORE INSERT ON public.successbrian_outbox
  FOR EACH ROW EXECUTE FUNCTION clamp_outbox_priority();
```

## Follow-up Questions Pushed to Brian
1. **Throttle meghan cadence?** Reduce from 60s cycles to 15min quiet windows. Would cut volume ~99%.
2. **DealsDesk eBay activity?** Only 3 eBay finds today (154 total listings across all sources in 24h). Normal slow day or scraper issue?

## Verification
- Trigger created successfully
- Existing high-priority delivered rows left untouched (26,591 rows with priority=50 — harmless once delivered)
- Future INSERTs from any agent will be clamped to 1-3

## Lessons
- Always check `priority` distribution in outbox when a single agent dominates volume
- DB triggers are a clean enforcement mechanism when multiple writers can't be trusted to honor conventions
- The trigger fixes the symptom; the root cause (agent emission cadence) still needs Brian's decision
