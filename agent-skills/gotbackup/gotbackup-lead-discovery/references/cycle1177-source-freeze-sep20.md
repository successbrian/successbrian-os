# Cycle #1177 (Sep 20 2026, 04:00) — Source Freeze + Over-Aggressive Quality Gates

**Date**: 2026-09-20T04:00:51.311996
**Total candidates**: 525 across 11 sources
**Verified leads**: 0 (0.0% pass rate)
**Result**: `[]` — WARNING: No new prospects found. File unchanged.

## Critical Findings (Sep 20)

### 1. SOURCE FREEZE CONFIRMED (Primary Root Cause)
Query: `SELECT source, COUNT(*) as total, COUNT(*) FILTER (WHERE created_date >= '2026-09-19' AND created_date < '2026-09-21') as in_window, MIN(created_date) as oldest, MAX(created_date) as newest FROM people.people WHERE source IN (...) GROUP BY source;`

Results showing 0 in-window records:
- npi_atlanta: 45569 total, 0 in_window (latest: Aug 19 23:42)
- npi_fresno_metro: 29632 total, 0 in_window (latest: Aug 19 23:43)
- cslb_contractors: 21965 total, 0 in_window (latest: Aug 19 23:43)
- fresno_search: 11859 total, 0 in_window (latest: Aug 19 23:43)
- lslbc_la_contractors: 3786 total, 0 in_window (latest: Aug 19 23:50)
- health-scout: 3094 total, 0 in_window (latest: Aug 28 00:43 — historical backfill, no new data since Aug 19)
- npi_visalia: 2303 total, 0 in_window (latest: Aug 13 00:33)
- npi_clovis: 1772 total, 0 in_window (latest: Aug 13 00:32)
- six_state_scraper: 805 total, 0 in_window (latest: Sep 08 12:38 — but all records are placeholder/government contact pages)
- fastexpert_realtor: 669 total, 0 in_window (latest: Jul 11 16:00 — all records are duplicates)

**Conclusion**: 8/11 sources have ZERO new data since Aug 19. The cycle is processing stale data — no amount of filter fixing will yield leads until sources refresh.

### 2. OVER-AGGRESSIVE QUALITY GATES (Secondary Amplifier)
Even if sources were fresh, the current filters reject viable leads:

A. **isdigit() bug blocks .gov emails**:
   - Line 237: `if local.isdigit(): return True` (rejects emails like 2546@elpasotexas.gov, 1864@elpasotexas.gov)
   - Line 264: Exception for .gov emails with name fragments exists but is UNREACHABLE because isdigit() check comes first
   - Example: melissa.torres@austintexas.gov (Sep 19 cycle) has local part "melissa.torres" — passes isdigit() check (contains dots/letters) and would be rescued by name-fragment logic, but numeric-only locals like "2546" are killed prematurely.

B. **JUNK_DOMAINS over-blocking legitimate ISPs**:
   - JUNK_DOMAINS set contains 100+ entries including:
     - att.net, sbcglobal.net, bellsouth.net, comcast.net, cox.net, charter.net
     - ymail.com, earthlink.net, juno.com
   - These are legitimate personal email domains — blocking them eliminates valid contractor/nurse leads who use ISP emails.

C. **Role accounts still caught**:
   - JUNK_DOMAINS catches info@, billing@, sales@ domains even when paired with valid names
   - Example: info@diamondgolf.mx (Sep 19 cycle log) rejected despite potentially being a valid business contact

### 3. SQL FILTER CONFIRMED CORRECT (Not the Issue)
- Verified identical across `/home/agents/workspace/cycle1177_find_apply.py` and `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`
- Pattern: `AND primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\\.com$'`
- No script divergence this cycle — unlike Sep 16 where workspace version had empty filter

### 4. REJECTION BREAKDOWN (525 leads)
- Bad email: ~65% (mostly .gov numeric locals killed by isdigit(), legitimate ISP domains in JUNK_DOMAINS)
- Placeholder name: ~15% (six_state_scraper = 77% placeholder/org names)
- Name/email mismatch: ~12% (e.g., Alfonso Castro: al@cfelectricinc.com)
- Duplicate name: ~8% (fastexpert_realtor 100% dup, health-scout heavy dup)

## Recommendations

### IMMEDIATE ACTIONS (Sep 20)
1. **SUSPEND 5 REPLACEABLE SOURCES** (until refresh or replacement):
   - cslb_contractors
   - lslbc_la_contractors
   - fastexpert_realtor
   - fresno_search
   - atlanta_church_staff
   *Rationale: These sources have zero new data since Aug 19 and are contributing to noise.*

2. **FIX isdigit() LOGIC**:
   - Move .gov/.org/.us exception BEFORE isdigit() check OR
   - Modify isdigit() check: `if local.isdigit() and not (email.endswith('.gov') or email.endswith('.org') or email.endswith('.us')): return True`

3. **AUDIT JUNK_DOMAINS**:
   - Remove legitimate ISP domains: att.net, sbcglobal.net, bellsouth.net, comcast.net, cox.net, charter.net, ymail.com, earthlink.net, juno.com
   - Keep only truly problematic domains (e.g., example.com, test.com, yourdomain.com)
   - Consider name-fragment whitelist: if email local part contains 3+ consecutive letters from the person's first/last name, do NOT reject even if domain is in JUNK_DOMAINS

### LONGER TERM (Sep 21+)
4. **REPLACE PERMANENTLY DEAD SOURCES**:
   - six_state_scraper (scrapes government contact pages, not individuals)
   - fastexpert_realtor (100% duplicate upstream data)
   *Look for new sources: county contractor boards, state nursing license verifiers, etc.*

5. **IMPLEMENT SOURCE FREEZE DETECTION**:
   - Add pre-cycle check: if >50% of target sources have 0 records created in last 30 days, alert and suggest source review
   - Query: `SELECT source, COUNT(*) FILTER (WHERE created_date >= NOW() - INTERVAL '30 days') FROM people.people WHERE source IN (...) GROUP BY source HAVING count = 0;`

## Connection to Prior Learning
- **Sep 16**: Root cause was EMPTY SQL_FREE_EMAIL_FILTER (script divergence)
- **Sep 18**: Root cause was FILTER PRESENT ≠ FILTER CORRECT (JUNK_DOMAINS too narrow, only blocked .com free email)
- **Sep 20**: Root cause is SOURCE FREEZE + OVER-AGGRESSIVE GATES (sources stale, filters too aggressive)

The Sep 20 cycle demonstrates that even with perfect SQL filtering, zero-result cycles can occur from:
1. Source data exhaustion/freeze
2. Over-aggressive downstream validation
Both must be checked when diagnosing 0/0 across all sources.

See also: references/cycle1177-results-0918-run2.md (Sep 18 filter-present-not-correct analysis), references/source-remediation-decision.md (pause/replace framework)