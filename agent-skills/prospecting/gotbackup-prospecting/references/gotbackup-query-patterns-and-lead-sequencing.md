# Got Backup Query Patterns and Lead Sequencing Best Practices

## Efficient Database Querying

To avoid PostgreSQL connection timeouts on large datasets in the people_unified database:

### Query Optimization Techniques
1. **Start Simple, Add Filters Incrementally**
   - Begin with basic profession filtering: `WHERE occupation ILIKE '%nurse%'`
   - Add email validation incrementally: `AND primary_email LIKE '%@%' AND primary_email LIKE '%.%'`
   - Add geographic filters last: `AND state = 'CA'`

2. **Use Efficient Email Validation**
   - Instead of complex regex: `LIKE '%@%'` and `LIKE '%.%'`
   - This catches most valid email formats while being much faster than regex
   - For stricter validation: `AND primary_email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'`

3. **Limit Before Complex Operations**
   - Apply `LIMIT` before `ORDER BY RANDOM()` when possible
   - Example: `SELECT * FROM people.people WHERE occupation ILIKE '%teacher%' AND primary_email LIKE '%@%' LIMIT 1000 ORDER BY RANDOM() LIMIT 10`

4. **Segment Large Queries**
   - Break large OR blocks into separate queries by profession category
   - Query geographically: one state at a time for nationwide searches
   - Use UNION ALL to combine results if needed

5. **Timeout Recovery**
   - If a query times out (>10 minutes), break it down:
     - By profession sub-type (e.g., "nurse practitioner" vs "registered nurse")
     - By geographic region (state or metro area)
     - By source type if querying specific source columns

### Lead Number Sequencing Protocol

When appending new leads to `/home/successbrian/gotbackup-agent-output/leads-found.md`:

1. **Identify Next Available ID**
   ```bash
   # Extract all numeric IDs from data lines
   grep '^| [0-9]' leads-found.md | sed -E 's/^\| ([0-9]+) \|.*/\1/' | sort -n | tail -1
   ```

2. **Maintain Format Consistency**
   - Header/summary lines: Double pipes `||` 
   - Data lines: Single pipe `|`
   - Always lead with spaces for alignment: `| 123456 | **NAME** | ... |`
   - Include source attribution in final column: `| source_name |`

3. **Footer Updates**
   - Update "Last updated:" date to current date (YYYY-MM-DD)
   - Increment "NEW LEADS ADDED" by batch size
   - Increment "TOTAL LEADS" by batch size  
   - Increment heartbeat cycle number
   - Increment "STRAIGHT CYCLES" counter

### Validation Checks
Before considering a cycle complete:
- [ ] All new leads follow the exact format of existing entries
- [ ] Justification text explains specific data vulnerability and Got Backup solution
- [ ] Source identifiers are accurate and traceable
- [ ] No duplicate leads (check against deployed-names set if available)
- [ ] Footer statistics are mathematically correct

## New for Cycle #700: Untapped Sources & Diversity Sequencing

**New untapped sources** (verified to have emails + occupation data, NOT yet in leads-found.md as of cycle 700):
- `npi_chicago_aurora` — 198 Nurse Practitioners with emails (IL, Aurora metro)
- `npi_chicago_joliet` — 194 NPs with emails (IL, Joliet metro)
- `npi_chicago_elgin` — 206 NPs with emails (IL, Elgin metro)
- `npi_visalia` — 66 NPs with emails (CA, Visalia)
- `church-directory` — 7 pastors/church staff with emails (MN, Winona)
- `oliabo_edina_bloomington_direct_jun18|https://www.bloomington.k12.mn.us/khs/staff-directory` — 42 teachers with emails (MN, Bloomington)

**Previously untapped large reserve:** `npi_nashville` (general source, 1,345 NPs with primary_email — distinct from `npi_nashville_Nurse_Practitioner` sub-source already used).

**Diversity sequencing strategy:** Set `MAX_PER_SOURCE = 2` and interleave source ordering across professions (e.g., nurses → pastors → nurses → teachers → nurses) so a single profession doesn't fill all 10 slots. See `references/cycle-700-fresh-sources-and-diversity.md` for full details.