# people.pipelines Schema Reference

## Table: people.pipelines (people_unified database)

```sql
CREATE TABLE people.pipelines (
    id                  integer PRIMARY KEY,
    person_id           integer NOT NULL REFERENCES people.people(id),
    pipeline            text NOT NULL,
    status              text NOT NULL CHECK (status IN (
        'suspect', 'prospect', 'customer', 'downline', 'upline',
        'crossline', 'closed_won', 'closed_lost', 'dormant', 'never_approached'
    )),
    date_entered        date,
    date_exited         date,
    entry_method        text,
    exited_reason       text,
    lead_score          smallint,
    notes               text,
    created_at          timestamp without time zone DEFAULT now(),
    updated_at          timestamp without time zone DEFAULT now(),
    city                text,
    state               text,
    country             text DEFAULT 'US',
    email_id            integer REFERENCES people.emails(id),
    phone_id            integer REFERENCES people.phones(id),
    preferred_contact   text,
    temperature         text CHECK (temperature IN ('cold','warm','hot')),
    ready_close         boolean DEFAULT false,
    forecast_revenue    numeric(12,2),
    forecast_close_date date,
    distributor_track   boolean DEFAULT false,
    post_zoom_nurture   boolean DEFAULT false,
    last_engagement_at  timestamp with time zone
);
```

## Key Indexes

```sql
-- Primary targeting index (pipeline + status + person_id)
CREATE INDEX idx_pipelines_pipeline_status_personid
ON people.pipelines (pipeline, status, person_id);

-- Active pipeline members
CREATE INDEX idx_pipe_active
ON people.pipelines (pipeline, status)
WHERE status NOT IN ('closed_won','closed_lost','dormant');

-- Pipeline name lookup
CREATE INDEX idx_pipe_name ON people.pipelines (pipeline);

-- Person's pipelines
CREATE INDEX idx_pipe_person ON people.pipelines (person_id);

-- Status filter
CREATE INDEX idx_pipe_status ON people.pipelines (status);

-- Lead score ordering
CREATE INDEX idx_pipe_lead_score ON people.pipelines (lead_score);

-- Temperature filter
CREATE INDEX idx_pipe_temperature ON people.pipelines (temperature);
```

## Triggers

```sql
-- Forces new entries to 'suspect' status
CREATE TRIGGER validate_pipeline_insert
BEFORE INSERT ON people.pipelines
FOR EACH ROW EXECUTE FUNCTION validate_pipeline_insert();

-- Validates status changes
CREATE TRIGGER validate_pipeline_status
BEFORE UPDATE OF status ON people.pipelines
FOR EACH ROW EXECUTE FUNCTION validate_pipeline_status_change();
```

## Status Values (CHECK constraint)

- `suspect` — Cold lead, never contacted
- `prospect` — Engaged, showing interest
- `customer` — Active buyer/user
- `downline` — In your downline
- `upline` — Your upline/sponsor
- `crossline` — Same level, different leg
- `closed_won` — Converted successfully
- `closed_lost` — Explicitly lost
- `dormant` — No recent activity
- `never_approached` — Fresh, never contacted

## Temperature Values

- `cold` — No engagement
- `warm` — Some engagement
- `hot` — Active, ready to close