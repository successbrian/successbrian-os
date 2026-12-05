# Cycle #1177 JUNK_DOMAINS Version Divergence — Investigation (Sep 18)

**Date**: 2026-09-18
**Status**: CONFIRMED secondary cause of zero-yield after SQL filter fix

## Summary

After the SQL_FREE_EMAIL_FILTER was confirmed populated in all three cycle1177 script versions (Sep 16 fix), Cycle #1177 still produced 0 verified prospects on Sep 18. Root cause analysis identified a **32-domain gap** in JUNK_DOMAINS between the gotbackup (cron) version and the workspace/scripts versions.

## JUNK_DOMAINS Count Comparison

| Script Location | JUNK_DOMAINS Count | SQL Filter | Status |
|-----------------|-------------------|------------|--------|
| `/home/agents/workspace/cycle1177_find_apply.py` | 86 | ✅ Populated (16 providers) | ✅ Production pattern |
| `/home/agents/workspace/scripts/cycle1177_find_apply.py` | 101 | ✅ Populated (16 providers + ymail in FREE_EMAIL_RE) | ✅ Most comprehensive |
| `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py` | **59** | ✅ Populated (16 providers) | ⚠️ **Cron version — missing 32 domains** |

## Missing Domains (in workspace/scripts but NOT in gotbackup)

32 domains present in workspace/scripts versions but absent from gotbackup:

```
a-lectriccompany.com, asapind.net, benefitmall.com, bluebonnethaven.com,
camtel.net, cdpaxiom.com, cfcsa.com, dallascollege.edu, fallscountytitle.com,
gci.org, grjelectric.com, guardiantitleco.com, gwu.edu, hcahealthcare.com,
hwh1887.com, jaldennis.com, memorialhermann.org, moore-tx.com,
mulleninsurance.com, mw-e.com, nm.com, raymondgroup.com, rbfcu.org,
sorrelslaw.com, summitmetalscorp.com, thegrassoutlet.com, tpscpas.com,
tsitrucks.com, ubh.com, uthscsa.edu, welchcontractservices.com, zachrygroup.com
```

## Why This Matters

These 32 domains appear frequently in the cslb_contractors dataset as **non-free-email** addresses (they're not gmail/yahoo/hotmail). They survive the SQL filter but are junk/corporate/gov/employer-join-error emails. The gotbackup version's `is_bad_email()` accepts them; the workspace version correctly rejects them.

### DB Reality (verified via query)
- Total cslb_contractors: 21,965 records
- Surviving SQL filter (non-free email): 8,594 (39%)
- Top 100 by `id DESC`: ALL 100 survive the SQL filter
- But many of those 100 have these 32 missing junk domains

### Sample domains found in top-100 recent cslb records (all pass SQL filter):
```
cfcsa.com, gwu.edu, co.lynn.tx.us, benefitmall.com, akingump.com,
moore-tx.com, ssfcu.org, uthscsa.edu, lonestarnationalbank.com,
INETREC.COM, parmercounty.texas.gov, wellsfargo.com, dfps.texas.gov,
schmidtlaw.com, att.net, rgu.us.com, jaldennis.com, dwcomm.com
```

## Diagnostic Protocol

When a cycle returns 0/0 with SQL filter confirmed populated:

1. Count JUNK_DOMAINS in all three script versions
2. If counts differ by 5+, the version with fewest domains is the bottleneck
3. Check which version the cron job actually executes (prompt/workdir in jobs.json)
4. Sync the most comprehensive JUNK_DOMAINS list to all three locations
5. Verify with `ast.parse()` on all three versions

## Key Lesson

**SQL filter fix ≠ zero-yield resolution.** The Sep 16 fix confirmed SQL filter was populated in all three versions, but the gotbackup version's JUNK_DOMAINS deficit persisted as a secondary zero-yield cause. Always verify JUNK_DOMAINS counts across versions, not just SQL filter presence.
