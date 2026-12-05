# Currently Active Sources for Got Backup Prospecting (Cycle #731)

Based on recent heartbeat cycle verification, these sources consistently yield fresh leads:

## Verified Active Sources
- `unified_agents|ca_dre_roster` - Real Estate Agents/Brokers (CA)
- `npi_fresno_metro` - Health Educators (CA Central Valley)
- `chicago_search` - School Counselors (CA Central Valley)

## Sources Requiring Verification
Some historical sources may have zero active records and should be checked before use:
- `cslb_contractors` (showed 0 records in recent checks)
- `npi_chicago_aurora`, `church-directory`, `npi_chicago_joliet`, `npi_visalia`, `npi_chicago_elgin`
- `bloomington_khs_teacher`, `fec_donor`, `npi_atlanta`, `npi_nashville_Social_Worker`
- `unified_agents|fl_dbpr`, `atlanta_church_staff`

## Source Activity Check Query
To verify a source is active before querying:
```sql
SELECT count(*) 
FROM people.people 
WHERE sources @> ARRAY['source_name']::text[];
```