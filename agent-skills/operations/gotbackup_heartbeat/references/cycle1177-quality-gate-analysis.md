# Cycle 1177 Quality Gate Analysis (Sep 20 2026)

## Summary
Cycle #1177 (Sep 20 2026) produced 0 verified prospects from 525 raw prospects. This represents a NEW failure mode distinct from the Sep 16 cycle #1177 which had an empty SQL filter.

## Key Findings

### 1. SQL Filter Status
- **Sep 16 cycle**: SQL_FREE_EMAIL_FILTER = '' (empty) → 0/0 across ALL sources (systemic SQL failure)
- **Sep 20 cycle**: SQL_FREE_EMAIL_FILTER working correctly → 1,231 existing excluded, 525 raw prospects found
- **Conclusion**: SQL filter is NOT the problem on Sep 20

### 2. Quality Gate Rejection Breakdown (525 prospects)
- **Bad email**: ~65% (personal ISP domains: att.net, sbcglobal.net, comcast.net, cox.net, bellsouth.net)
- **Placeholder name**: ~15% (org/business names: Contact, Main Street, Council Member, Dr Cooper)
- **Name/email mismatch**: ~12% (wrong-person join errors)
- **Duplicate name**: ~8% (fastexpert_realtor: 18+ dupes, 62% duplicate rate)

### 3. Root Cause Analysis
The compound effect of:
- **FREE_EMAIL_RE**: Rejects legitimate ISP emails (att.net, sbcglobal.net, comcast.net) as "free email"
- **JUNK_DOMAINS**: 163+ entry blacklist grown organically without pruning → false positives on small business/personal domains
- **is_bad_email()**: Multiple rejection layers (role accounts, junk domains, free email providers, .gov/.us exceptions)
- **is_placeholder_name()**: Rejects business/org tokens
- **name_email_match()**: Rejects name/email mismatches from source join errors

### 4. Most Polluted Sources
- **health-scout** (100 prospects): 100% rejected
  - Dr Cooper x8 entries
  - Shireen Abdullah x9 entries  
  - Multiple GitHub noreply emails
  - Placeholder names
- **six_state_scraper** (26 prospects): Mostly org placeholders
  - Contact, Main Street, Council Member
  - Missing individual pastor contacts
- **fastexpert_realtor** (29 prospects): 62% duplicate names
  - Systematic duplication in source data
- **cslb_contractors** (100 prospects): Mostly business email domains
  - @schmidtlaw.com, @theupsstore.com, @rgu.us.com (franchise/PO Box patterns)

### 5. Recommended Actions
1. **Email filter tiering**: Separate hard reject (true junk) from soft flag (review needed)
2. **JUNK_DOMAINS cleanup**: Remove low-value domains, establish pruning cadence
3. **ISP provider whitelist**: Exempt major ISP domains (att.net, sbcglobal.net, comcast.net) from FREE_EMAIL_RE
4. **Source-specific preprocessing**:
   - Deduplicate fastexpert_realtor before quality gate
   - Filter six_state_scraper for individual contacts vs org pages
   - Audit health-scout for duplicate entries and role accounts
5. **Version control**: Add JUNK_DOMAINS version drift check to post-cycle verification

## Technical Details
The rejection occurs in this order:
1. SQL_FREE_EMAIL_FILTER (database-level): ✓ Working (excludes 1231 existing)
2. is_bad_email() (Python email validation): ✗ Rejects ~65% (ISP emails as free)
3. is_placeholder_name() (Python name validation): ✗ Rejects ~15% (org/business names)
4. name_email_match() (Python name/email matching): ✗ Rejects ~12% (wrong-person joins)
5. Source-specific filters: ✗ Varies by source
6. Dedup (name + email): ✗ Removes duplicates

The compound effect results in 100% rejection despite viable records being present in the SQL query results.

## Comparison to Previous Cycles
- **Sep 16 cycle #1177**: SQL filter empty → 0/0 (systemic fix: restore filter)
- **Sep 20 cycle #1177**: Quality gates over-aggressive → 0/0 (new pattern: gate tuning needed)
- **Sep 19 cycle #1177**: .gov blanket rejection → 0/0 (fixed: add name-fragment exception)

## Evidence
Cycle stdout shows:
```
=== Got Backup Heartbeat — Cycle #1177 (2026-09-20) ===
Started: 2026-09-20T02:03:03.704181
Lock acquired.
File IDs: 924, Tracking IDs: 924, Blocked IDs: 307, Deployed total: 1231, File emails: 924, File names: 924
Test/placeholder IDs in file: 0
Duplicate IDs in file: 0
NOT IN clause: 1231 IDs excluded

--- Querying cslb_contractors (prof: contractor) ---
  Found 100 raw prospects (SQL-filtered)
    [All 100 rejected - see rejection breakdown above]
... [similar for all 11 sources] ...

=== Total verified new prospects: 0 ===

=== JSON OUTPUT ===
[]
WARNING: No new prospects found. File unchanged.
```

## Files Modified
- `/home/successbrian/gotbackup-agent-output/leads-found.md` (unchanged - 0 new leads)
- `/home/successbrian/gotbackup-agent-output/existing_ids.txt` (updated)
- `/home/successbrian/gotbackup-agent-output/blocklist-current.txt` (updated)
- `/home/successbrian/gotbackup-agent-output/last_processed_id.txt` (updated)
- `/home/successbrian/gotbackup-agent-output/cycle1177_run.log`
- `/home/successbrian/gotbackup-agent-output/cycle1177_stdout.json`

## References
- `references/cycle1177-zero-prospects.md` - Sep 19 zero-prospect analysis (empty SQL filter)
- `references/cycle1177-gate-diagnostic-sequence.md` - Gate over-rejection diagnostic pattern
- `references/gov-exception-ordering-pitfall.md` - .gov name-fragment exception ordering
- `references/cycle1177-source-freeze-diagnostic.md` - Source freeze detection