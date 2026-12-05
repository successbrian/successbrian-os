# Empty Scan Handling — When Grep Returns Nothing But Conflicts Exist

**Trigger**: 6am conflict detection audit where `grep -rl` for stale patterns (R720, DDR3, gamma-pipeline, etc.) returns empty but you KNOW prior conflicts were queued.

## The Pattern (Sep 18, 2026+)

The primary hotdir scan (`grep -rl "R720|DDR3 server|..." collector/hotdir/workspace-files/`) returned 0 files on Sep 18. But existing open conflicts (#487, #489, #508, #542) from Sep 3-17 were still unresolved.

## Why Empty Scans Don't Mean "Clean"

1. **Already-queued conflicts are tracked in `ecosystem_central.public.questions`, not in files**. An empty grep means no NEW files match the patterns, not that existing questions are resolved.
2. **Files may have been cleaned/updated since last audit** but Brian hasn't reviewed the queued questions.
3. **Some conflicts live in documents NOT in the scanned directories** (e.g., ECOSYSTEM_ARCHITECTURE.md in custom-documents matches different patterns than the standard R720/DDR3 scan).

## What To Do When Scan Is Empty

1. **Check existing open questions** — query for still-open conflicts from prior audits:
   ```bash
   PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d ecosystem_central -c "
   SELECT id, LEFT(question_text, 80) as q, created_at FROM public.questions
   WHERE source_agent='altair' AND status='open' AND question_text ILIKE '%stale%'
      OR question_text ILIKE '%outdated%' OR question_text ILIKE '%R720%'
      OR question_text ILIKE '%DDR3%' OR question_text ILIKE '%A2A%'
   ORDER BY created_at DESC LIMIT 12;"
   ```
2. **If open conflicts exist from >3 days ago**: Note them in the dream. They're NOT resolved — they're awaiting Brian's review. Don't report "0 conflicts" when the backlog shows open items.
3. **If you find NEW patterns not covered by standard grep**: Queue these as NEW conflicts even though they don't match the standard pattern set.
4. **Dream language**: "X NEW conflicts found. Y existing conflicts still open (from DD-MMM)." NOT "0 conflicts found" when there's an unresolved backlog.

## Cross-Check: Architecture Docs

Always check ECOSYSTEM_ARCHITECTURE.md in custom-documents even if grep is clean. These docs contain agent counts, service lists, hardware architecture, and communication topology that don't match standard grep patterns but are high-value conflict targets.

## Verification

If count > 0 and some were created >3 days ago, the audit found a backlog, not a clean slate.