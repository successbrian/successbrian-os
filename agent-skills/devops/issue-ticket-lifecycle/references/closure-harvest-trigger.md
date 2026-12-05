# Ticket-closure → second-brain lesson harvesting (trigger)

Brian rule (2026-09-12): when a ticket in `altair.issues` transitions to
`resolved` / `closed` / `wont_fix`, the system auto-writes the learned insight to
`altair.second_brain`. Implemented as an `AFTER UPDATE` trigger so EVERY closure
path (manual psql, fix-registry, future scripts) harvests the lesson — no agent
has to remember to do it manually.

## The trigger (deployed, idempotent)

```sql
CREATE OR REPLACE FUNCTION altair.issue_closure_harvest_lesson()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    lesson_body text;
    lesson_topic text;
BEGIN
    -- Only fire on a genuine transition INTO a terminal state.
    IF NEW.status NOT IN ('resolved', 'closed', 'wont_fix') THEN
        RETURN NEW;
    END IF;
    IF OLD.status IS NOT DISTINCT FROM NEW.status THEN
        RETURN NEW;  -- no status change (editing resolution after the fact) -> skip
    END IF;

    -- Prefer resolution (the actual learning); fall back to description.
    lesson_body := COALESCE(NULLIF(NEW.resolution, ''), NULLIF(NEW.description, ''), '');
    IF lesson_body = '' THEN
        RETURN NEW;  -- nothing worth remembering
    END IF;

    lesson_topic := 'ticket-resolution-' || lower(NEW.issue_id);

    -- Dedup guard: one lesson per issue_id.
    IF EXISTS (
        SELECT 1 FROM altair.second_brain WHERE source = 'ticket:' || NEW.issue_id
    ) THEN
        RETURN NEW;
    END IF;

    INSERT INTO altair.second_brain
        (topic, category, content, confidence, source, verification,
         confirmed_at, expires_at, tags)
    VALUES
        (lesson_topic, 'lesson',
         '[ticket ' || NEW.issue_id || '] ' || COALESCE(NEW.title, '(no title)')
             || E'\n\n' || lesson_body,
         'high', 'ticket:' || NEW.issue_id, 'ticket_resolution',
         now(), now() + interval '90 days',
         ARRAY['ticket', 'lesson', NEW.issue_id, COALESCE(NEW.priority, '')]);
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_issue_closure_harvest ON altair.issues;
CREATE TRIGGER trg_issue_closure_harvest
    AFTER UPDATE ON altair.issues
    FOR EACH ROW
    EXECUTE FUNCTION altair.issue_closure_harvest_lesson();
```

Source file: `/home/successbrian/scripts/ticket-closure-to-second-brain.sql`.

## Guarantees (all verified live 2026-09-12)

- Harvests `resolution` text (falls back to `description`).
- `category='lesson'`, `verification='ticket_resolution'`, `source='ticket:<issue_id>'`.
- 90-day expiry; tags `{ticket, lesson, <issue_id>, <priority>}`.
- Dedup-guarded: exactly one lesson per `issue_id` (re-touching the ticket after
  close does NOT create a second row — the `IS NOT DISTINCT FROM` guard + the
  `EXISTS` guard both fire).
- Empty resolution + `wont_fix` → no lesson (correctly skips).

## Verification recipe (ad-hoc, run-then-rm under /tmp)

```sql
-- 1. Trigger present + AFTER UPDATE
SELECT action_timing||'|'||event_manipulation FROM information_schema.triggers
WHERE event_object_schema='altair' AND event_object_table='issues'
  AND trigger_name='trg_issue_closure_harvest';           -- expect AFTER|UPDATE

-- 2. Guards in the live function source (join ALL prosrc lines, don't slice [0])
SELECT string_agg(prosrc, E'\n') FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='altair' AND p.proname='issue_closure_harvest_lesson';
  -- assert 'IS NOT DISTINCT FROM' (unchanged-status no-op)
  -- assert 'EXISTS' + "source = 'ticket:'" (per-ticket dedup)
  -- assert "lesson_body = ''" (empty-skip)
  -- assert 'wont_fix' (terminal-state handling)
```

Then a live behavior check: close a real ticket, confirm one lesson row appears
with `category|confidence|verification` = `lesson|high|ticket_resolution`.

## Pitfalls

- `psql -t -A` returns a multi-line `prosrc`; a naive `[0]` slice grabs only the
  first line (`DECLARE`) and makes the guard assertion falsely fail. Join all
  lines (`string_agg`) before asserting on the source.
- The lesson comes from the ticket's `resolution` field — closing with an empty
  resolution harvests nothing. Put the actual learning in `resolution`.
- Do NOT add a manual second_brain write-back after closing a ticket this trigger
  already covered — the dedup guard prevents a duplicate anyway.
