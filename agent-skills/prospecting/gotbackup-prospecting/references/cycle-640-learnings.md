# Cycle #640 Learnings — Got Backup Prospecting

## Key Discoveries from Cycle #640 (2026-08-26)

### 1. Backup File Structure
- Primary file `/home/successbrian/gotbackup-agent-output/leads-found.md` contains only header/cycle info
- Actual lead data stored in `.bak` files: `leads-found.md.bak`, `leads-found.md.bak.cycleXXX`, etc.
- Most recent backup: `leads-found.md.backup_YYYYMMDD_HHMMSS` format
- To find current cycle: `grep -o "CYCLE #[0-9]\+" <most_recent_backup> | head -1`

### 2. Lead Entry Format
```markdown
| ID | **Name** | Profession | Location | Why Got Backup | Source |
```
- Name must be **bolded**
- Location format: "City, ST" (e.g., "Minneapolis, MN") or "City, Country"
- Why text: 1-2 sentences explaining data vulnerability and Got Backup value
- Source: typically `people_unified.people.people` for DB-sourced leads

### 3. Location Extraction from Bios
Patterns to search for in bio_text:
- `, [A-Z][A-Z]` → captures "City, ST" patterns
- `in [A-Z][a-z]* , [A-Z][A-Z]` → captures "in City, ST" patterns
- Fallback: "Various Locations" if no clear location found

### 4. Profession Matching SQL Patterns
```sql
-- Real Estate Agent
bio_text ILIKE '%real estate%' OR bio_text ILIKE '%realtor%' OR 
bio_text ILIKE '%agent%' OR bio_text ILIKE '%broker%' OR 
bio_text ILIKE '%property%' OR bio_text ILIKE '%listing%' OR 
bio_text ILIKE '%home%' OR bio_text ILIKE '%house%'

-- Nurse
bio_text ILIKE '%nurse%' OR bio_text ILIKE '%rn%' OR 
bio_text ILIKE '%lpn%' OR bio_text ILIKE '%cna%' OR 
bio_text ILIKE '%registered nurse%' OR 
bio_text ILIKE '%licensed practical nurse%'

-- Pastor
bio_text ILIKE '%pastor%' OR bio_text ILIKE '%minister%' OR 
bio_text ILIKE '%priest%' OR bio_text ILIKE '%rabbi%' OR 
bio_text ILIKE '%imam%' OR bio_text ILIKE '%clergy%' OR 
bio_text ILIKE '%rev%' OR bio_text ILIKE '%reverend%' OR 
bio_text ILIKE '%chaplain%'

-- Teacher
bio_text ILIKE '%teacher%' OR bio_text ILIKE '%educator%' OR 
bio_text ILIKE '%professor%' OR bio_text ILIKE '%instructor%' OR 
bio_text ILIKE '%faculty%' OR bio_text ILIKE '%tutor%' OR 
bio_text ILIKE '%teaching%'

-- Small Biz Owner
bio_text ILIKE '%owner%' OR bio_text ILIKE '%entrepreneur%' OR 
bio_text ILIKE '%founder%' OR bio_text ILIKE '%ceo%' OR 
bio_text ILIKE '%small business%' OR bio_text ILIKE '%self employed%' OR 
bio_text ILIKE '%freelance%' OR bio_text ILIKE '%consultant%' OR 
bio_text ILIKE '%self-employed%' OR 
bio_text ILIKE '%licensed contractor%' OR 
bio_text ILIKE '%licensed %' OR 
bio_text ILIKE '%business owner%'
```

### 5. Email Deduplication Process
1. Extract all existing emails from latest backup:
   ```bash
   grep -o '[a-zA-Z0-9._%+-]\+@[a-zA-Z0-9.-]\+[a-zA-Z]\{2,\}' \
     /home/successbrian/gotbackup-agent-output/leads-found.md.backup_* | sort -u
   ```
2. Filter DB results to exclude these emails
3. Use `DISTINCT ON (primary_email)` to handle duplicates within query results

### 6. Cycle Number & Lead Count Determination
- Current cycle: extract from backup file header
- Total leads: extract "**Total leads in this list:** X" from backup
- New cycle number = last cycle + 1
- New total leads = last total + number of new leads deployed

### 7. Validation Checks
- Verify lead ID sequencing (no gaps)
- Confirm all emails are new (not in existing backup)
- Check profession classifications are accurate
- Ensure location follows "City, ST" format when possible
- Validate Why text explains specific data vulnerability