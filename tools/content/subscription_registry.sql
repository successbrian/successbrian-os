-- B56 piece 4 (content-system s2b part 1, cycle 2134): unified
-- subscription registry foundation. Spec CONTENT_SYSTEM_SPEC.md
-- addendum B3 (Brian 2026-11-28): per-person x per-surface
-- subscription state across Substack, systeme.io, and others.
-- Idempotent; safe to re-run. Imports land in later s2b pieces.

-- systeme.io is a ruled email surface (B1/B3) but had no channel row;
-- the registry's surface list is audience_channels, so it needs one.
insert into successbrian_os.audience_channels (slug, name, kind, notes)
values ('systeme-io', 'systeme.io', 'email',
        'Email campaigns/nurture surface beside Substack (Brian 2026-11-28, content spec B1/B3). Warm/engaged only, never cold.')
on conflict (slug) do nothing;

create table if not exists successbrian_os.subscription_registry (
    id           bigserial primary key,
    person_key   text not null,  -- normalized email (lower, trimmed)
    surface      text not null
                 references successbrian_os.audience_channels (slug),
    status       text not null default 'subscribed'
                 check (status in ('subscribed', 'unsubscribed', 'unknown')),
    source       text not null default 'manual',
    first_seen_at timestamptz not null default now(),
    last_seen_at  timestamptz not null default now(),
    unique (person_key, surface)
);

create index if not exists subscription_registry_surface_idx
    on successbrian_os.subscription_registry (surface, status);
