# Email Quality Management

## Role Email Blocklist

These email prefixes are NEVER allowed in the database — they are organizational/role accounts, not personal emails:

```
info, sales, orders, support, admin, hello, contact, team, jobs,
hr, careers, help, noreply, no-reply, newsletter, press, media,
marketing, billing, accounts, feedback, privacy, legal, abuse,
postmaster, webmaster, office, manager, director, booking,
reservations, enquiry, inquiries, customer, service, editor,
recruitment, talent, partnerships, vendors
```

## Duplicate Detection SQL Patterns

### Same email across different leads
```sql
SELECT e.email, COUNT(DISTINCT e.lead_id) as lead_count,
       array_agg(DISTINCT l.full_name) as names,
       array_agg(DISTINCT l.city) as cities
FROM lead_scraper.lead_emails e
JOIN lead_scraper.oliabo_leads l ON l.id = e.lead_id
GROUP BY e.email
HAVING COUNT(DISTINCT e.lead_id) > 1
ORDER BY COUNT(DISTINCT e.lead_id) DESC;
```
If cities differ → SUSPICIOUS (shared email). If same city → REVIEW (duplicate entry).

### Role/generic email audit
```sql
SELECT e.email, l.full_name, l.city, l.source
FROM lead_scraper.lead_emails e
JOIN lead_scraper.oliabo_leads l ON l.id = e.lead_id
WHERE e.email ~* '^(info|contact|hello|admin|support|office|career|help|team|jobs|hr|noreply|no-reply)@';
```

### Suspicious domain check
```sql
SELECT e.email, l.full_name
FROM lead_scraper.lead_emails e
JOIN lead_scraper.oliabo_leads l ON l.id = e.lead_id
WHERE e.email ~* '\\.(png|jpg|gif|css|js|svg|ico)$';
```

### Duplicate dedup (keep earliest, mark rest as pending)
```sql
WITH dupes AS (
  SELECT id, email,
    ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) as rn
  FROM lead_scraper.oliabo_leads
  WHERE email IS NOT NULL AND email != ''
    AND (status = 'new' OR status = 'pending')
)
UPDATE lead_scraper.oliabo_leads o
SET status = 'pending',
    notes = COALESCE(notes, '') || ' | Duplicate — set to pending for Meghan enricher'
FROM dupes d
WHERE o.id = d.id AND d.rn > 1;
```

## Send Scheduling Logic

For leads with multiple emails, stagger across biweekly events:
- send_order=1 → next event (e.g. June 11)
- send_order=2 → event after that (e.g. June 25)
- send_order=3 → 2 events later (e.g. July 9)

Never send to more than one email for the same person on the same day (The Teresia Lathe Rule).

### Dedup Pattern: One Email Per Address Per Event

When the same email address appears multiple times in a send batch (from duplicate `oliabo_leads` entries), keep only the highest quality one:

```sql
WITH ranked AS (
  SELECT e.id, e.email, e.quality_score,
    ROW_NUMBER() OVER (PARTITION BY e.email ORDER BY e.quality_score DESC, e.id) as rn
  FROM lead_scraper.lead_emails e
  WHERE e.planned_send_date = '2026-06-11'
    AND e.is_bouncing = FALSE
)
UPDATE lead_scraper.lead_emails e
SET planned_send_date = NULL, target_event = NULL
FROM ranked r
WHERE e.id = r.id AND r.rn > 1;
```

This removed 108 duplicates from the June 11 batch in production (June 10, 2026).

## Email Staging Migration (lead_emails)

When migrating emails from oliabo_leads.email (semicolon-separated) to lead_emails (one per row):

```sql
INSERT INTO lead_scraper.lead_emails (lead_id, email, email_type, quality_score, source, verified, created_at)
SELECT 
    id,
    trim(unnest(string_to_array(regexp_replace(email, '[,;]', ';', 'g'), ';'))) as single_email,
    'primary',
    COALESCE(quality_score, 50),
    source,
    TRUE,
    COALESCE(discovered_at, NOW())
FROM lead_scraper.oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND NOT (email ~* '^(info|sales|orders|...)@')  -- block role emails
ON CONFLICT (lead_id, email) DO NOTHING;
```

## Related Scripts

| Script | Purpose |
|--------|---------|
| `~/.hermes/scripts/email-quality-manager.py` | Ingest new emails, mark bounce/inbox_full, report, role email filtering |
| `~/.hermes/scripts/email-send-scheduler.py` | Assign send orders per lead, schedule across biweekly events, next-batch query |
| `~/.hermes/scripts/email-quality-checker.py` | Duplicate detection, role email audit, suspicious domain flagging, merge leads |
| `~/.hermes/scripts/email-shared-resolver.py` | Social lookup (holehe + Instagram) to verify shared emails → unlink from wrong leads |
| `~/.hermes/scripts/email-tracker.py` | HTTP open/click tracker daemon |
| `~/.hermes/scripts/send-batch-emails.py` | Send personalized email batches |
| `~/.hermes/scripts/city-tagger.py` | Region tagging (edina_50mi/mn_other/out_of_state) in metadata jsonb |

## City Region Tagging

Email scheduling depends on `oliabo_leads.metadata->>'region'` for location filtering. The `city-tagger.py` script runs daily at 7am via cron (`oliabo-city-tagger`). It classifies every untagged lead:

- `edina_50mi` — Edina + 50-mile radius (primary send target)
- `mn_other` — Rest of Minnesota
- `out_of_state` — Everywhere else
- `unknown` — No recognizable city

The `email-send-scheduler.py` only schedules leads tagged `edina_50mi`. If the city tagger hasn't run, new leads won't get scheduled.
