# people_unified Schema Quick Reference

Database: `people_unified` (localhost:5432)
Schema: `people`
Owner: postgres (tables), gamma_fleet (inserts)

## Core Tables

### people.people
1.77M rows. Main person record.

Columns: id, first_name, last_name, source, sources[], city, state, country, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags[], deceased, birthdate, extra_data(jsonb), status, occupation, smoker, diabetic, weightloss, pain, interests[], mlm_companies[]

Status enum: suspect, prospect, customer, downline, upline, crossline, vendor, other
Lead score: 0-99

### people.emails
1.47M rows. Normalized emails.

Columns: id, person_id (FK), email, email_type, source

### people.phones
2.97M rows. Normalized phones.

Columns: id, person_id (FK), phone, phone_type

### people.addresses
1.29M rows.

Columns: id, person_id (FK), street, city, state, zip, country, address_type

### people.social_profiles
62 rows (currently). 

Columns: id, person_id (FK), platform, profile_url, handle, username, followers, following, bio

### people.mlm_affiliations
56 rows.

Columns: id, person_id (FK), company, role, date_joined, date_left, is_current, rank, source, notes

### people.personal_connections
357K rows. Person-to-person links.

Columns: id, person_id (FK), connected_name, connected_person_id (FK), source, notes

### people.tasks
185K rows. Action items per person.

Columns: id, person_id (FK), task_type, due_date, status, priority (1-9), assigned_to, notes

### people.pipelines
6.5K rows. Pipeline stage tracking.

Columns: id, person_id (FK), pipeline_name, status, notes

### people.bios
56 rows. Bio text.

Columns: id, person_id (FK), bio_text, source

### people.urls
56 rows.

Columns: id, person_id (FK), url, url_type, title, source

### Other tables (empty/light)
conversations, email_tracking, social_connections

## Key Indexes
- people: idx_people_name (last_name, first_name), idx_people_city, idx_people_state, idx_people_status
- People: idx_people_msv (WHERE msv_date IS NULL — unfilled lookups)
- Tags/extra_data: GIN indexes on tags[] and extra_data

## Typical Insert Pattern (Existing Member Exclusion)

```sql
-- Person
INSERT INTO people.people (first_name, last_name, source, primary_email, lead_score, status)
VALUES ('John', 'Doe', 'existing_member_discovery', 'john@example.com', 0, 'other');

-- Get id from RETURNING, then:
INSERT INTO people.mlm_affiliations (person_id, company, role, is_current, source, notes)
VALUES (pid, 'CompanyName', 'member', true, 'existing_member_discovery', 'Already a member');

INSERT INTO people.pipelines (person_id, pipeline_name, status, notes)
VALUES (pid, 'CompanyName', 'closed', 'Already a member. Closed proactively.');
```

## Connection String (from K11-Alpha)
```bash
sudo -u postgres psql -d people_unified
```
