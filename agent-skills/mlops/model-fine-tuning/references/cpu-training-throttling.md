# CPU Thermal Throttling During Training (Jun 26, 2026)

## Real-Time Observations

**Hardware:** AMD Ryzen 9 8945HS (mobile CPU, not designed for sustained 24/7 load)
**Max temp limit:** Tctl critical = 105°C
**Observed temp:** 93.4°C (stable, under limit)

## Throttling Behavior

When the CPU hits thermal limits, it automatically:
1. Reduces clock frequency (from 5.2GHz down)
2. Shows `R` in STAT column (process is throttled)
3. Training step times increase: 6-12 min/step observed in logs

## User Query Response

**Q:** "did we damage our cpu? of de de throttling save it?"

**A:** No damage. CPU's built-in thermal protection kicked in. The `R` in process STAT means the kernel is already throttling CPU frequency. Training continues safely at reduced speed.

## Key Facts

- Ryzen 8945HS is a mobile CPU — designed for burst workloads, not sustained full-core usage
- `nice 15` applied to training process has minimal effect on thermal throttling
- `cpulimit` works but process still shows high CPU% due to kernel scheduling
- The safest approach: let the CPU's own thermal throttling handle it
- Training will just take longer (estimates already account for this)

## Monitoring Query

```sql
SELECT 
  metrics->>'step' as step,
  metrics->>'epoch' as epoch,
  metrics->>'elapsed_hours' as hours,
  notes
FROM altair.training_runs 
WHERE id = 27;
```

## Temp Check Command

```bash
sensors | grep -E "(Tctl|edge)"
```