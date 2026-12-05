# Got Backup Lead Format and Process

## Lead Entry Format

Each lead entry in `/home/successbrian/gotbackup-agent-output/leads-found.md` follows this format:

```markdown
||| # | **Name** | Profession | Location | Why GotBackup | Source ||
|||---|------|------------|----------|----------------|--------||
||| #### | **[Full Name]** | [Profession] | [City, State] | [Specific reason why Got Backup fits this profession] | [Source] ||
```

### Key Formatting Rules:
- Lead numbers are sequential (####)
- Name is bolded with asterisks (**Name**)
- Profession is specific and descriptive
- Location follows "City, State" format
- Why Got Backup section explains the specific data vulnerability for this profession
- Source indicates where the lead was found (e.g., oliabo, web_search, etc.)
- Double pipes (||) are used as column separators
- Table headers use triple colons for alignment (:-:)

## Why Got Backup Fits Each Profession

When documenting why Got Backup is relevant for each profession, focus on:

### For Healthcare Professionals (Nurses, Doctors, Therapists):
- Handle HIPAA-protected patient records
- Often self-employed or contract workers without employer IT backup
- Patient records, treatment notes, and schedules are irreplaceable
- One device loss could mean lost patient trust and compliance issues

### For Educators (Teachers, Professors, Instructors):
- Handle student records, grades, lesson plans, and educational materials
- Often lack employer-backed IT solutions for personal teaching materials
- Years of curriculum development and student work could be lost
- Professional credentials and certifications need protection

### For Ministry Leaders (Pastors, Ministers, Clergy):
- Handle sensitive counseling records and sermon preparations
- Manage congregational data and ministry documents
- Often lack employer IT safety net for digital archives
- Records of marriages, baptisms, and other ceremonies are irreplaceable

### For Real Estate Professionals:
- Handle client contracts, property listings, transaction documents
- Business relies on client trust and confidentiality
- One device loss could mean lost listings and client relationships
- Transaction documents and client records are business-critical

### For Entrepreneurs/Small Business Owners:
- Handle all business records including financials, client data, and operational docs
- No employer IT safety net - one device loss could mean losing years of business records
- Business continuity depends on access to critical records
- Client lists, contracts, and intellectual property need protection

## Database Query Patterns

### Finding Prospects by Tags:
The `people.people.tags` array contains searchable keywords for filtering:

```sql
-- Find real estate professionals
SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.primary_email, p.lead_score, p.tags, p.source
FROM people.people p
WHERE p.tags && ARRAY['real_estate']
AND p.primary_email IS NOT NULL 
AND p.primary_email != ''
LIMIT 10;

-- Find healthcare professionals
SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.primary_email, p.lead_score, p.tags, p.source
FROM people.people p
WHERE EXISTS (SELECT 1 FROM UNNEST(p.tags) AS tag WHERE tag ILIKE '%npi%' OR tag ILIKE '%health%' OR tag ILIKE '%wellness%')
AND p.primary_email IS NOT NULL 
AND p.primary_email != ''
LIMIT 10;

-- Find educators
SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.primary_email, p.lead_score, p.tags, p.source
FROM people.people p
WHERE EXISTS (SELECT 1 FROM UNNEST(p.tags) AS tag WHERE tag ILIKE '%teacher%' OR tag ILIKE '%educator%' OR tag ILIKE '%professor%' OR tag ILIKE '%instructor%' OR tag ILIKE '%school%' OR tag ILIKE '%principal%' OR tag ILIKE '%dean%' OR tag ILIKE '%faculty%')
AND p.primary_email IS NOT NULL 
AND p.primary_email != ''
LIMIT 10;

-- Find ministry leaders
SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.primary_email, p.lead_score, p.tags, p.source
FROM people.people p
WHERE EXISTS (SELECT 1 FROM UNNEST(p.tags) AS tag WHERE tag ILIKE '%pastor%' OR tag ILIKE '%minister%' OR tag ILIKE '%clergy%' OR tag ILIKE '%priest%' OR tag ILIKE '%rabbi%' OR tag ILIKE '%imam%')
AND p.primary_email IS NOT NULL 
AND p.primary_email != ''
LIMIT 10;

-- Find entrepreneurs/business owners
SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.primary_email, p.lead_score, p.tags, p.source
FROM people.people p
WHERE EXISTS (SELECT 1 FROM UNNEST(p.tags) AS tag WHERE tag ILIKE '%entrepreneur%' OR tag ILIKE '%business owner%' OR tag ILIKE '%self employed%' OR tag ILIKE '%freelancer%' OR tag ILIKE '%sole proprietor%' OR tag ILIKE '%small biz%')
AND p.primary_email IS NOT NULL 
AND p.primary_email != ''
LIMIT 10;
```

### Handling Query Timeouts:
Due to the large size of the `people.people` table (200M+ rows), exact COUNT queries may time out. Instead:

1. Use specific WHERE clauses to limit result sets
2. Leverage the `tags` array for efficient filtering
3. Always include `p.primary_email IS NOT NULL AND p.primary_email != ''` to ensure contactability
4. Use LIMIT clauses to prevent overwhelming results
5. For general counts, rely on `pg_class.reltuples` instead of `COUNT(*)` when available

## Duplicate Prevention

Before adding a lead to the file:
1. Check if the email already exists in the leads file
2. Verify the person hasn't been added in recent cycles
3. Confirm the lead has a valid, personal email address (not generic info@ addresses)
4. Check the source to ensure diversity of lead channels

## Cycle Tracking

Each deployment cycle should include:
1. Sequential cycle number increment
2. List of new leads added (typically 5-10 per cycle)
3. Category breakdown of leads by profession
4. Source breakdown of leads by origin
5. Pipeline milestones noting achievements
6. Footer with total leads and straight cycles count

Example footer:
**Generated by Altair -- Got Backup All-Arounder -- 2026-08-26 Heartbeat #641 -- 6 NEW LEADS -- 4,654 TOTAL LEADS -- 285 STRAIGHT CYCLES**- ID: SET