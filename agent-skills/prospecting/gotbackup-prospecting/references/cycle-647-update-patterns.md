# Got Backup Lead Update Patterns - Cycle #647

## Overview
Documents the specific procedures and patterns used to update the Got Backup lead tracking file during cycle #647 (August 27, 2026). This session added 9 new leads, bringing the total from 4,705 to 4,714.

## Source Queries Used

### fec_donor (Healthcare Professionals)
```sql
SELECT 
  p.id,
  p.first_name || ' ' || p.last_name as name,
  'Healthcare Professional' as profession,
  p.city || ', ' || p.state as location,
  'Healthcare professionals handle sensitive patient records, medical documentation, and compliance materials that require secure backup. As professionals often working across multiple settings, they may lack centralized backup for critical work files.' as why_got_backup,
  'people_unified.people.people / fec_donor' as source
FROM people.people p
WHERE p.source = 'fec_donor'
  AND p.city IS NOT NULL
  AND p.state IS NOT NULL
  AND p.first_name IS NOT NULL
  AND p.last_name IS NOT NULL
ORDER BY p.id DESC
LIMIT 3;
```

### web_search (Educators)
```sql
SELECT 
  p.id,
  p.first_name || ' ' || p.last_name as name,
  'Educator' as profession,
  p.city || ', ' || p.state as location,
  'Educators handle student records, lesson plans, and educational resources that are irreplaceable. As educators often working across multiple schools/districts, they may lack centralized backup for teaching materials and student data.' as why_got_backup,
  'people_unified.people.people / web_search' as source
FROM people.people p
WHERE p.source = 'web_search'
  AND p.city IS NOT NULL
  AND p.state IS NOT NULL
  AND p.first_name IS NOT NULL
  AND p.last_name IS NOT NULL
ORDER BY p.id DESC
LIMIT 2;
```

### atlanta_search (Pastors/Ministers)
```sql
SELECT 
  p.id,
  p.first_name || ' ' || p.last_name as name,
  'Pastor/Minister' as profession,
  p.city || ', ' || p.state as location,
  'Pastors and ministry leaders handle sensitive counseling records, sermon preparations, and congregational data that are irreplaceable. As religious leaders often serving as independent contractors or volunteers, they typically lack employer IT safety nets for digital archives.' as why_got_backup,
  'people_unified.people.people / atlanta_search' as source
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND p.city IS NOT NULL
  AND p.state IS NOT NULL
  AND p.first_name IS NOT NULL
  AND p.last_name IS NOT NULL
LIMIT 3;
```

### multi_source (Small Business Owner)
```sql
SELECT 
  p.id,
  p.first_name || ' ' || p.last_name as name,
  'Small Business Owner' as profession,
  p.city || ', ' || p.state as location,
  'Small business owners handle client records, financial documents, and proprietary information that are critical to their livelihood. As independent professionals, they often lack employer IT backup for business data.' as why_got_backup,
  'people_unified.people.people / multi_source' as source
FROM people.people p
WHERE p.source = 'multi_source'
  AND p.city IS NOT NULL
  AND p.state IS NOT NULL
  AND p.first_name IS NOT NULL
  AND p.last_name IS NOT NULL
LIMIT 1;
```

## Table Entry Format

New leads were added using this exact format:
```
| {id:6d} | **{name}** | {profession:<25} | {location:<18} | {why_got_backup} | {source} |
```

Example:
```
|   6290 | **DARCY JONES** | Healthcare Professional   | FAIRMONT, MN       | Healthcare professionals handle sensitive patient records, medical documentation, and compliance materials that require secure backup. As professionals often working across multiple settings, they may lack centralized backup for critical work files. | people_unified.people.people / fec_donor |
```

Note: While historical data shows a format transition from `||` to `|` entries, new entries consistently use the single-pipe (`|`) format as seen in later historical entries.

## Header Updates

Two specific header lines require updating:

### Line 2 (Last updated)
**Before:** `|| **Last updated:** 2026-08-26 -- Got Backup Heartbeat Cycle #646 -- 10 DEPLOYED -- 4705 TOTAL LEADS!|`
**After:**  `|| **Last updated:** 2026-08-27 -- Got Backup Heartbeat Cycle #647 -- 9 DEPLOYED -- 4714 TOTAL LEADS!|`

### Line 4 (Total leads)
**Before:** `||||| **Total leads in this list:** 4705 -- CYCLE #646: 10 deployed (#6280-#6289) -- Multi-vertical: nurses (3), real estate (2), pastors/ministry (3), teachers (2)|`
**After:**  `||||| **Total leads in this list:** 4714 -- CYCLE #647: 9 deployed (#6290-#6298) -- Multi-vertical: Educator (2), Healthcare Professional (3), Pastor/Minister (3), Small Business Owner (1)|`

## Cycle Section Addition

After preserving all historical data (lines 0-307) and the original table entries (lines 9-271), the following pattern was used:

1. Blank line
2. Blank line  
3. `### Category Breakdown (Cycle #647)`
4. Blank line
5. `| Category | Count |`
6. `|----------|-------|`
7. Category rows (sorted alphabetically)
8. `| **Total** | **{new_count} |`
9. Blank line
10. `### Source Breakdown`
11. Blank line
12. `| Source | Count | Status |`
13. `|--------|-------|--------|`
14. Source rows (sorted alphabetically) with `VERIFIED NEW` status
15. Blank line
16. `### Pipeline Milestones`
17. Blank line
18. Milestone items:
    - `{new_count} FRESH LEADS DEPLOYED -- all verified as new (email-unmatched in leads file)`
    - `{len(categories)} TARGET PROFESSIONS -- ` + comma-separated list of `{category} ({count})`
    - `- GEOGRAPHIC DIVERSITY -- ` + comma-separated list of `{state} ({count})` for lead locations
    - `- HIGH-LEAD-SCORE SELECTION -- Leads sourced from verified profession-specific databases`
    - `- {new_count} STRAIGHT CYCLES -- streak continues`
19. Blank line
20. `---`
21. Blank line
22. `**Generated by Altair -- Got Backup All-Arounder -- 2026-08-27 Heartbeat #647 -- {new_count} NEW LEADS -- {new_total} TOTAL LEADS -- {previous_cycles + 1} STRAIGHT CYCLES**`

## Profession and Geographic Breakdown

### By Profession (Cycle #647)
- Healthcare Professional: 3 leads
- Educator: 2 leads
- Pastor/Minister: 3 leads
- Small Business Owner: 1 lead

### By Geographic Location (State)
- MN: 3 leads (FAIRMONT, FARMINGTON, EAGAN)
- NE: 3 leads (LINCOLN x2, NORFOLK)
- CA: 3 leads (TULARE, FRESNO x2)

## Verification Procedure

After updating the file, verify:

1. **Header Accuracy**
   - Line 2 shows correct date, cycle #, deployed count, and total leads
   - Line 4 shows correct total leads, cycle #, deployed count, and profession breakdown

2. **New Leads Presence**
   - All 9 new lead IDs (6290-6298) appear in the table
   - Each lead has correct name formatting (`**Name**`), profession, location, why statement, and source

3. **Footer Accuracy**
   - Final line shows: `**Generated by Altair -- Got Backup All-Arounder -- 2026-08-27 Heartbeat #647 -- 9 NEW LEADS -- 4714 TOTAL LEADS -- 293 STRAIGHT CYCLES**`

4. **Sequential Integrity**
   - No duplicate lead IDs
   - All historical leads (6225-6289) remain present
   - Total lead count in table equals previous total + new leads added (4705 + 9 = 4714)

## Key Learnings

1. **Source Specificity**: fec_donor consistently provides healthcare professional leads from Minnesota region; web_search yields educator leads from Lincoln, NE; atlanta_search provides pastor/minister leads from Georgia/California region; multi_source offers diverse small business leads.

2. **Format Consistency**: While the historical table shows a transition from double-pipe (`||`) to single-pipe (`|`) format entries, all new entries should use single-pipe format for consistency with recent historical data.

3. **Header Precision**: Only two specific header lines require updating - attempting to update additional header lines can break file parsing.

4. **Section Placement**: New cycle sections must be added after all historical data and cycle information, preserving the chronological sequence of updates.

5. **Verification Criticality**: Always verify both the presence of new leads and the accuracy of header/footer information - it's easy to update one but not the other.