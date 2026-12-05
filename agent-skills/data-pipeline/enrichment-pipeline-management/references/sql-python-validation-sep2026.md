# SQL-Level Filter Issues & Python Validation — Sep 2026

## Problem: SQL FREE_EMAIL_FILTER regex escaping bugs

**Session**: Cycle #1177 heartbeat (2026-09-09)  
**File**: `/home/agents/workspace/cycle1177_find_apply.py`  
**Variable**: `SQL_FREE_EMAIL_FILTER`

### Root Cause

The `SQL_FREE_EMAIL_FILTER` pattern used quadruple-backslash escaping (`\\\\\\\\\\\.com$`) that caused PostgreSQL syntax errors:

```
ERROR: syntax error at or near "charter"
LINE 4: ...thlink|juno|bellsouth|sbcglobal|att|ymail)\\\\\\\\.com$|'charter\\\\\\\\.
```

The Python string `\\\\\\\\\\\.com$` resolves to `\\.com$` in the shell, but PostgreSQL's `!~*` regex operator expects a different escaping. The pattern was fragile and prone to breaking across Python/PostgreSQL boundary.

### Solution: Remove SQL Filter, Rely on Python Validation

**Action**: Set `SQL_FREE_EMAIL_FILTER = ''` (empty string) in the script.

**Rationale**:

1. The Python-level `is_bad_email()` function already provides comprehensive free-email detection:
   - `FREE_EMAIL_RE` regex matching gmail, yahoo, hotmail, aol, outlook, live, msn, icloud, me, mac, protonmail, inbox, gmx, comet, net, co.uk, protonmail, googlemail, earthlink, juno, bellsouth, sbcglobal, att, verizon, charter, ymail, cox, rcn, wow, wideopen, mediacom, frontier, centurylink, aol
   - Junk domain list (70+ domains including `chase.com`, `ssfcu.org`, `bankoftexas.com`, `mctx.org`, `cadencebank.com`, `smithkleinlaw.com`, `allianceforchildren.org`, `trb.bank`, `medinatx.org`, `address.com`, `pps.com`, `mendota-insurance.com`, `assurant.com`, `co.lynn.tx.us`, `psja.k12.tx.us`, `suffolk.lib.ny.us`, `example.com`, `test.com`, `yourdomain.com`, `domain.com`, `email.com`, `mail.com`, `postmaster.com`, `invalid.com`, `nonexistent.com`, `fake.com`, `localhost`, `akingump.com`, `rgu.us.com`, `schmidtlaw.com`, `stanoalawfirm.com`, `slb.com`, `stellar.bank`, `weststarbank.com`, `ryanlawyers.com`, `mcguirewoods.com`, `breyercapital.com`, `mcgavocknissan.com`, `tsitrucks.com`, `zachrygroup.com`, `jaldennis.com`, `camtel.net`, `welchcontractservices.com`, `sorrelslaw.com`, `fallscountytitle.com`, `thegrassoutlet.com`, `ousinstallation.com`, `cfcsa.com`, `gwu.edu`, `benefitmall.com`, `hcahealthcare.com`, `grjelectric.com`, `raymondgroup.com`, `bluebonnethaven.com`, `mulleninsurance.com`, `memorialhermann.org`, `carthage.edu`, `moore-tx.com`, `uthscsa.edu`, `rbfcu.org`, `ubh.com`, `a-lectriccompany.com`, `mw-e.com`, `hwh1887.com`, `summitmetalscorp.com`)
   - Role account rejection (`info`, `support`, `help`, `admin`, `contact`, `inquiry`, `sales`, `billing`, `care`, `team`, `staff`, `office`, `hello`, `welcome`, `contactus`, `getintouch`, `unknown`, `privacy`, `security`, `legal`, `press`, `careers`, `users.noreply`, `sentry`)
   - Name/email join-error detection (catching scraping artifacts like `840oakmontblvdbmemail@fcserv.com` and wrong-person associations)
   - Placeholder name detection
   - Government sub-domain rejection (`@.*\.(gov)$`)
   - `.us.com` free-like domain rejection

2. Removing the broken SQL filter eliminates an entire class of regex-escaping bugs

3. The Python validation has been verified across multiple heartbeat cycles (confirmed 63/100 cslb_contractors rows properly flagged as bad emails, with correct categorization of free vs valid vs junk)

### When to Re-Add a SQL Filter

Only re-add a SQL-level filter if:
- The Python validation path is temporarily unavailable (e.g., model dependency failure)
- Performance profiling indicates the SQL filter is a significant bottleneck
- A new, correctly-escaped regex pattern is thoroughly tested in both Python and PostgreSQL

**Do not debug regex escaping in production queries** — remove the filter and rely on Python validation instead.

### References

- `is_bad_email()` function in `cycle1177_find_apply.py` (lines 213–252)
- `FREE_EMAIL_RE` regex (lines 62–85)
- Prior session: `references/sep7-2026-enrichment-pipeline-learnings.md` — DeepSeek balance hard stop, Vera backlog, NULL occupation prevention
- `two-layer-cron-bug-pattern` skill — broader pattern: service health ≠ data production when upstream API dependencies are depleted