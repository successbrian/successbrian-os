# Cycle #1177 Sep 18 22:00 — CONFIRMED Zero-Prospect Run

**Date**: 2026-09-18 22:00 CDT
**Cycle**: #1177 (third run this day)
**Result**: 0 verified prospects (522 raw, 100% rejection)
**File**: Unchanged (no new leads written)
**SBOS**: goal#2007, task#15464

---

## Per-Source Rejection Breakdown

| Source | Raw | Bad Email | Placeholder | Name/Email Mismatch | Duplicate | Total Rejected |
|--------|-----|-----------|-------------|---------------------|-----------|----------------|
| cslb_contractors | 100 | 68% | 3% | 6% | 0% | 100 |
| lslbc_la_contractors | 100 | 70% | 4% | 12% | 0% | 100 |
| npi_atlanta | 40 | 75% | 5% | 15% | 0% | 40 |
| six_state_scraper | 27 | 30% | 37% | 33% | 0% | 27 |
| fastexpert_realtor | 29 | 0% | 0% | 4% | 100% | 29 |
| health-scout | 100 | 35% | 20% | 35% | 8% | 100 |
| npi_clovis | 10 | 60% | 0% | 30% | 10% | 10 |
| npi_visalia | 19 | 53% | 0% | 42% | 5% | 19 |
| npi_fresno_metro | 3 | 67% | 0% | 33% | 0% | 3 |
| fresno_search | 94 | 50% | 9% | 35% | 0% | 94 |
| **TOTAL** | **522** | | | | | **522** |

## Key Observations

- **SQL_FREE_EMAIL_FILTER confirmed present** in all 3 script versions (workspace, scripts, gotbackup). Sep 16 fix holding. This is NOT a filter configuration failure.
- **All 10 active sources produced 0 verified leads simultaneously** — systemic source data quality collapse.
- **Government/corporate domains dominate**: .gov, .org, .edu, .bank, .law, .us.org emails are the primary rejection category across contractor and NPI sources.
- **fastexpert_realtor**: 29/29 (100%) duplicate names — upstream deduplication problem, not per-record fixable.
- **health-scout**: 35% name/email mismatch + 20% placeholder + heavy GitHub noreply (`users.noreply.github.com`) contamination.
- **NPI sources (4)**: All failing with similar pattern — institutional emails + name/email mismatch.
- **six_state_scraper**: 37% placeholder names (city council contacts, "Maplewood Golf", "Coon Rapids Contact") — hitting institutional pages, not individual pastor records.

## Rejection Reason Taxonomy (all 522)

1. **Bad email** (~65%): Government (.gov, .org), corporate (.bank, .law, .com employer), ISP free (.net, .edu)
2. **Placeholder name** (~15%): "Hugo Rosales", "Coon Rapids Contact", "William L.", "Timothy J.", "Customer Care"
3. **Name/email mismatch** (~12%): Email belongs to different entity (e.g., "Priscilla Cuevas" → store6552@theupsstore.com)
4. **Duplicate name** (~8%): Concentrated in fastexpert_realtor (29/29) and health-scout (5/100)

## Comparison to Earlier Sep 18 Runs

| Run | Time | Raw | Verified | Rate |
|-----|------|-----|----------|------|
| Run 1 | 00:40 | 661 | 6 | 0.9% |
| Run 2 | ~19:45 | 422 | 0 | 0.0% |
| Run 3 (this) | 22:00 | 522 | 0 | 0.0% |

Quality degraded from 0.9% → 0% within hours. Same-day collapse confirmed.

## Diagnostic Confirmed

This run validates the "Verification Gate Over-Rejection" diagnostic from `gotbackup-lead-operations` SKILL.md Systemic Zero-Prospect Events §4:
- SQL filter correct ✓
- Infrastructure healthy (enrichment running) ✓
- JUNK_DOMAINS populated ✓
- **BUT**: is_bad_email(), is_placeholder_name(), name_email_match() reject 100% of candidates
- **Most common cause**: blanket .gov rejection (government employees with name-matching emails are legitimate)

**Recommended fix**: .gov Name-Fragment Exception — if email local part contains 3+ char fragment matching first or last name, allow through. Generic role accounts (info@, hr@, support@) still reject. Expected recovery: 3-8 prospects/cycle from NPI and contractor sources.

## Three-Version Drift (UNRESOLVED)

JUNK_DOMAINS, FREE_EMAIL_RE, and BLOCKLIST_FILE differ across:
- /home/agents/workspace/cycle1177_find_apply.py
- /home/agents/workspace/scripts/cycle1177_find_apply.py
- /home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py

Cron runs the workspace root version (per CRON PROMPT OVERRIDE pattern). Version with fewest JUNK_DOMAINS is the bottleneck.
