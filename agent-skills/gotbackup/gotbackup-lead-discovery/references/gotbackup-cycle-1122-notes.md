# Got Backup Lead Discovery - Cycle #1122 Learnings (Continued)
**Session Date:** 2026-09-04
**Heartbeat Cycle:** #1122 (Continued from previous session)
**Agent:** Got Backup All-Arounder (Altair)

## Additional Learnings from Extended Session

### 1. oliabo_edina_leads Email Extraction Pattern
Discovered that oliabo_edina_leads table stores email addresses inconsistently:
- Some entries have dedicated email fields (rare)
- Most common pattern: Email addresses embedded in notes field as "Email: user@domain.com | [other text]"
- Some entries explicitly state "No public email found (uses contact form)"
- Some entries have only phone/address information in notes

**Action:** When querying oliabo_edina_leads, always extract email from notes field using regex pattern matching:
```sql
regexp_replace(regexp_replace(notes, '.*Email: ([^|]+).*', '\1'), 'Email: ([^|]+).*', '\1') as email
```
Then validate the result contains '@' symbol before considering it a valid email.

### 2. Multi-Table Strategy Optimization
Confirmed that checking multiple tables increases lead yield:
- oliabo_edina_leads: Best for Edina/local professionals with detailed role/occupation data
- oliabo_leads: Good for general leads with location_state breakdown
- people.people: Most comprehensive for occupation data but may have latency

**Action:** Implement staggered querying approach:
1. First query oliabo_edina_leads for hyper-local, high-intent leads
2. Then query oliabo_leads for broader geographic coverage  
3. Finally query people.people for comprehensive occupation matching
4. Deduplicate across all results before formatting

### 3. ID Source Integrity
Reinforced that using actual database IDs is critical for proper deduplication:
- Arbitrary ID ranges (like 900000000+) create collision risks
- Actual IDs enable reliable checking against people.lead table
- Source system IDs preserve provenance for audit trails

**Action:** Always use the native ID column from whichever table you're querying:
- oliabo_edina_leads.id
- oliabo_leads.id  
- people.people.id

### 4. Value Proposition Customization
Learned that tailoring the "Why Got Backup fits them" sentence increases lead quality:
- Chiropractors: Focus on patient records, treatment plans, HIPAA compliance
- Personal Trainers: Emphasize client data, appointment schedules, payment records
- Real Estate Agents: Highlight client listings, contracts, financial documents
- Teachers/Nurses: Stress confidential records, licensure, career continuity

**Action:** Create profession-specific value proposition templates:
- Healthcare: "Handles sensitive patient records, treatment plans, medication logs, and confidential health information. Often works across multiple facilities or as independent practitioners without centralized backup systems for critical work files and patient data."
- Fitness: "Manages client records, appointment schedules, payment information, and confidential business data. As independent practitioners, they often lack enterprise backup systems for critical work files and client information."
- Real Estate: "Handles sensitive client documents, contracts, closing documents, and personal client information. Often works as independent contractors or small business owners without enterprise-level IT backup."
- Education: "Manages student records, lesson plans, grades, parent communications, and confidential educational data. Often works across school and home devices without centralized backup for critical teaching materials."

## Session Results
- Added 10 new leads from oliabo_edina_leads table (8 personal trainers, 1 chiropractor, 1 wellness practitioner)
- All leads passed deduplication checks against both lead table and leads-found.md
- Updated running total in leads-found.md header
- Verified email extraction pattern works reliably for oliabo_edina_leads notes field

## Recommendations for Future Cycles
1. Standardize oliabo_edina_leads email extraction as a reusable SQL function
2. Create profession-specific value proposition library
3. Implement multi-table querying with weighted scoring (prioritize oliabo_edina_leads for local leads)
4. Add automated ID source validation to prevent arbitrary ID usage