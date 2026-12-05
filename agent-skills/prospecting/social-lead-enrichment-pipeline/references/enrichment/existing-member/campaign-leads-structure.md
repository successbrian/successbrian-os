# Campaign Leads Table Structure

## campaign_leads (via leads_db)

### Key Campaigns
- **Campaign 1**: Sipology/Steeped Tea distributors - source: Facebook/LinkedIn
- **Campaign 2**: Oliabo distributors - source: lead_staging conversion

### Columns
```
id | campaign_id | full_name | email | phone | whatsapp | social_platform | social_handle | profile_url | location | source_id | source_url | previous_company | previous_role | notes | enriched | verification_status | added_by | discovered_at | updated_at | pushed_to_alpha
```

### Status Values
- `unverified` - new leads, not yet validated
- `pending` - active pipeline prospects
- `closed` - remove from targeting (EXISTING MEMBER)

### Closure Pattern
```sql
-- Mark existing Oliabo distributors as closed in Oliabo pipeline
UPDATE campaign_leads 
SET verification_status='closed',
    notes='CLOSURE ON OLIAO PIPELINE: Already an Oliabo distributor - cannot promote Oliabo to an existing distributor.'
WHERE campaign_id='2';
```

## Notes on Type System
- `campaign_id` is TEXT, NOT integer - must quote values
- `verification_status` is an ENUM with values: unverified, pending, closed
- No `status` column exists - use `verification_status`