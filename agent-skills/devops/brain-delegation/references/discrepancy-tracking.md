# Discrepancy Tracking — Schema & Patterns

Table: `llm_trainer.altair.discrepancies` — created Jul 5, 2026.

## Schema

| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | |
| created_at | TIMESTAMPTZ | When detected |
| reviewed_at | TIMESTAMPTZ | When Brian reviewed |
| topic | TEXT | Short description |
| source_a | TEXT | First source (Gemini, DeepSeek, Coding Brain) |
| position_a | TEXT | What source A says |
| source_b | TEXT | Second source (Brian, hardware reality, documented behavior) |
| position_b | TEXT | What source B says |
| context | TEXT | Full situation |
| my_assessment | TEXT | Altair's analysis |
| brian_decision | TEXT | Brian's call (filled after review) |
| status | TEXT | unreviewed → reviewed → resolved / deferred / disagreed |
| severity | TEXT | critical / important / note |
| tags | TEXT[] | For filtering |
| resolved_by | TEXT | Who resolved it |

## Seed Data (3 records inserted Jul 5)

1. **Training: one model vs separate brains** — Gemini says merge, Brian says separate. Brian chose separate. Recorded for future reference.

2. **PostgreSQL: PgBouncer vs in-app reconnection** — Gemini says PgBouncer, we applied in-app try/except. Both valid for different scales. PgBouncer may be revisited at 200+ concurrent workers.

3. **Provider: free tier vs paid API** — Industry consensus says pay, Brian says free tiers with failover chain. Works for current cost structure.

## Query Patterns

Unreviewed discrepancies to surface:
```sql
SELECT topic, severity, source_a, position_a, source_b, position_b
FROM altair.discrepancies 
WHERE status = 'unreviewed' 
ORDER BY severity DESC, created_at DESC;
```

Resolved today:
```sql
SELECT topic, brian_decision 
FROM altair.discrepancies 
WHERE status = 'resolved' AND reviewed_at::date = CURRENT_DATE;
```

By severity:
```sql
SELECT severity, COUNT(*) FROM altair.discrepancies 
WHERE status = 'unreviewed' GROUP BY severity;
```

## Auto-Resolution Rules

During Crew 2 and deepnight windows, auto-resolve when:
- Severity = 'note' AND contradicts known Brian policy (no cloud, CPU-only, free tiers)
- >90% confidence (Altair) or >75% confidence (Meghan) that Brian would agree
- The discrepancy is informational (docs-vs-reality) not strategic

Always surface to Brian:
- Severity = 'critical' or 'important'
- Below confidence threshold
- Involves spending money or changing architecture
- Brian's standing order is unclear or may have changed
