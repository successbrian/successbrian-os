# MLM Coordination Tables

All MLM agents share `people.people`. These tables prevent duplicate prospecting across multiple MLMs.

## Coordination Rules
```sql
CREATE TABLE altair.mlm_coordination (
    id SERIAL PRIMARY KEY,
    mlm_agent TEXT NOT NULL,           -- oliabo-lead, gotbackup-lead
    priority INT DEFAULT 5,            -- 1=exclusive first contact
    cooldown_hours INT DEFAULT 168,    -- hours before another MLM can contact
    target_verticals TEXT[],
    status TEXT DEFAULT 'active'
);
```

## Prospect Availability Check
```sql
CREATE OR REPLACE FUNCTION altair.can_prospect_for_mlm(
    p_person_id INT, p_mlm_agent TEXT
) RETURNS BOOLEAN AS $$
-- Returns FALSE if another MLM contacted within cooldown
-- Returns TRUE if never contacted or cooldown expired
-- Re-contact own prospects after 48hr
$$ LANGUAGE plpgsql;
```

## Safe Prospect Query
```sql
SELECT * FROM altair.get_available_prospects('gotbackup-lead', 50);
-- Returns 50 people safe to prospect, sorted by lead_score
```

## When Contacting Someone
```sql
UPDATE people.people SET 
  mlm_companies = array_append(COALESCE(mlm_companies, '{}'), 'gotbackup-lead'),
  last_contact = NOW(),
  last_processed_by = 'gotbackup-lead'
WHERE id = 12345;
```
