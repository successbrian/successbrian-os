-- B56 piece 8 (content-system s4 slot writing, cycle 2138):
-- generalize campaignsdesk.article_slots from the one legacy Medium
-- slot (PK week alone) to per-publication weekly slots
-- (publication_ref, week, slot_no), per CONTENT_SYSTEM_SPEC.md s4.
-- Idempotent; safe to re-run. Legacy rows (publication_ref NULL)
-- are the legacy Medium slot and backfill to 'medium'.
-- Refusal rules stay in the DB where they can: unique(idea_id)
-- refuses double-slotting; the PK refuses two ideas in one slot.
-- Wrong-audience / filled-week refusal is the writer's job
-- (content_scheduler.py --apply), checked before insert.

alter table campaignsdesk.article_slots
    add column if not exists publication_ref text,
    add column if not exists slot_no int not null default 1,
    add column if not exists status text not null default 'planned',
    add column if not exists source text not null default 'legacy',
    add column if not exists planned_score numeric;

update campaignsdesk.article_slots
   set publication_ref = 'medium'
 where publication_ref is null;

alter table campaignsdesk.article_slots
    alter column publication_ref set not null;

do $$
begin
    if not exists (select 1 from pg_constraint
                    where conname = 'article_slots_publication_fk'
                      and conrelid = 'campaignsdesk.article_slots'::regclass) then
        alter table campaignsdesk.article_slots
            add constraint article_slots_publication_fk
            foreign key (publication_ref)
            references campaignsdesk.publications (ref);
    end if;
    if not exists (select 1 from pg_constraint
                    where conname = 'article_slots_status_check'
                      and conrelid = 'campaignsdesk.article_slots'::regclass) then
        alter table campaignsdesk.article_slots
            add constraint article_slots_status_check
            check (status in ('planned', 'done', 'missed', 'cancelled'));
    end if;
    if not exists (select 1 from pg_constraint
                    where conname = 'article_slots_slot_no_check'
                      and conrelid = 'campaignsdesk.article_slots'::regclass) then
        alter table campaignsdesk.article_slots
            add constraint article_slots_slot_no_check
            check (slot_no >= 1);
    end if;
    -- Replace the legacy week-only PK with the per-publication PK.
    if exists (select 1 from pg_constraint
                where conname = 'article_slots_pkey'
                  and conrelid = 'campaignsdesk.article_slots'::regclass
                  and pg_get_constraintdef(oid) = 'PRIMARY KEY (week)') then
        alter table campaignsdesk.article_slots
            drop constraint article_slots_pkey;
        alter table campaignsdesk.article_slots
            add constraint article_slots_pkey
            primary key (publication_ref, week, slot_no);
    end if;
end $$;

create index if not exists article_slots_week_idx
    on campaignsdesk.article_slots (week, publication_ref);
