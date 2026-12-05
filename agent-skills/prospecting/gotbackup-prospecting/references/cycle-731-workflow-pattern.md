# Got Backup Heartbeat Cycle Workflow (Cycle #731)

## Effective Query Pattern
The most efficient approach uses indexed array containment queries:

```sql
SELECT id, first_name, last_name, city, state
FROM people.people 
WHERE sources @> ARRAY['source_name']::text[]
ORDER BY random()
LIMIT N;
```

This leverages the `idx_people_source` index for fast lookups.

## Currently Active Sources (Verified Cycle #731)
Based on recent heartbeat cycles, these sources consistently yield fresh leads:

- `unified_agents|ca_dre_roster` - Real Estate Agents/Brokers (CA)
- `npi_fresno_metro` - Health Educators (CA Central Valley)
- `chicago_search` - School Counselors (CA Central Valley)

*Note: Some historical sources like `cslb_contractors` may show zero active records and should be checked before use.*

## Leads File Format Standardization
All entries in `/home/successbrian/gotbackup-agent-output/leads-found.md` must follow this exact format:

```
|||| {id} | **{first_name} {last_name}** | {profession} | {city}, {state} | {reason} | people_unified.people.people / {source} ||
```

Where `{reason}` should be a profession-specific explanation of why Got Backup is valuable.

## Safety-First Workflow
1. **Always verify source activity first** with a count query:
   ```sql
   SELECT count(*) FROM people.people WHERE sources @> ARRAY['source_name']::text[];
   ```

2. **Use append-only operations** for leads-found.md:
   ```bash
   cat >> leads-found.md << 'EOF'
   ...new entries...
   EOF
   ```

3. **Never use write_file or in-place edits** on leads-found.md - see gotbackup-leads-file-safety skill.

## Sample Reason Templates
- **Real Estate Agent**: "Real estate agents handle client contracts, property listings, transaction documents, and sensitive client data that are critical to their livelihood. As independent contractors, they often lack employer IT backup for their business files. One device loss could mean lost commissions, client trust, and business continuity. Got Backup provides automatic cloud protection for their business documents and client records at minimal cost."
- **Health Educator**: "Health educators handle sensitive patient records, health education materials, counseling notes, and confidential client information. As healthcare professionals often working across multiple facilities or in community settings, they may lack centralized backup for their work files and educational materials. Got Backup provides automatic cloud protection for their health records and professional documentation at minimal cost."
- **School Counselor**: "School counselors handle sensitive student records, counseling notes, educational plans, and confidential student information. As education professionals often working across multiple schools or districts, they may lack centralized backup for their work files and student data. Got Backup provides automatic cloud protection for their counseling records and educational materials at minimal cost."