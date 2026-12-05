# Dedup after the Aug 31 question_engine migration — RE-QUEUE rule

## What happened

The Aug 31 2026 schema migration DROPPED `altair.question_engine` (the old conflict-question table)
and carried over only 3 unrelated rows into `ecosystem_central.public.questions` (IDs 441–443).

The prior conflict questions that lived in the old table — housekeeper docs (old Q118), gamma
(`gamma_setup_brief.md`), DDR3 procurement scripts (old Q117/Q119), DL360 upgrade docs (old
Q128/Q138) — did **NOT** survive the migration. They are simply gone.

## Consequence for the daily 6am audit

When a stale-architecture grep hit (R720/R710/DDR3/housekeeper/gamma/A2A-only/no-PostgreSQL)
cross-references to a real SQLite-tracked doc, do **NOT** assume "already queued" from memory of an
old Q-number. The old Q-numbers no longer exist as pending rows.

Dedup MUST run against the live table:

```bash
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "
SELECT id, status, source_agent, left(question_text,70)
FROM ecosystem_central.public.questions
WHERE question_text ILIKE '%housekeeper%' OR question_text ILIKE '%gamma%'
   OR question_text ILIKE '%ddr3%' OR question_text ILIKE '%r720%'
   OR question_text ILIKE '%r710%' OR question_text ILIKE '%dl360%'
ORDER BY id DESC;"
```

If a genuinely-still-stale file is absent from that result set, **re-queue it** — it is not a
duplicate, it is a lost item. (Aug 31 2026: `gamma_setup_brief.md` + the two housekeeper docs were
re-queued as IDs 453/454 for exactly this reason.)

## Corollary

The `ecosystem_central.public.questions` table accumulates ~400 open questions. Status values are
`open` / `answered` / `archived` / `claimed` (no `pending`). Use `status='open'` when checking for
an already-queued conflict, not `pending`.
