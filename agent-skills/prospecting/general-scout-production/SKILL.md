---
name: general-scout-production
category: prospecting
description: Targeted sweep strategy when podcast RSS rotation exhausts.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# General Scout Production Patterns

## When Standard Rotation Yields 0 Inserts → Switch to Targeted Sweep

When a General Scout podcast RSS run with fresh terms returns 0 inserts (all deduped), the podcast pool for those niches is exhausted. The solution is NOT to re-run with different general terms — it's to run a **targeted professional sweep**.

**PROVED (Sep 16 2026):**
- Standard rotation (65 medical/conservation/aviation terms): **0 inserts** (86 unique emails all already in DB)
- Targeted RE/Contractor sweep (98 profession-specific terms): **39 inserts** from 767 podcasts checked

**Why it works:** The DB has 12,594+ podcast-rss leads covering medical, conservation, aviation, hobby, and craft niches. It does NOT have comprehensive coverage of real estate, contractor, legal, professional services, and personal services podcast hosts.

- **Targeted sweep script:** `/home/successbrian/scripts/general_scout_targeted_re_contractor_sep16.py`
  - 98 terms across RE agents/brokers, general contractors, home builders, renovation, plumbing, HVAC, roofing, CPA/tax, attorneys, coaches/trainers, chiropractors, therapists, teachers
  - RESULT_LIMIT=10, SEARCH_DELAY=0.5, FEED_DELAY=0.1
  - Full guard stack: BUSINESS_NAME_RE + positive `_is_person_name` gate + BAD_EMAIL_HOST_DOMAINS blocklist
  - Runtime: ~8 minutes for 98 terms
- **Verification script:** `/home/successbrian/scripts/gs_socrata_fresh_discovery_sep17.py` — Socrata fresh dataset discovery and ingestion with business-name guard
- **Verification procedures:** See `references/patched-db-creds-verification.md` for confirming patched DB credentials and trigger functionality
- **Socrata catalog API issues:** See `references/socrata-catalog-404-fallback.md` for fallback procedures when catalog returns 404

## Fresh Category Breakthrough (Sep 18 → Sep 19, CONFIRMED with live data)

**Sep 18**: 40 hobby/personal niches NOT in existing 13K+ pool → **25 INSERTED** (fresh categories were the ONLY net-new source).

**Sep 19**: Fresh hobby categories STILL producing but depleting rapidly:
- Sep 19 (12:31): 94 niches → 31 INSERTED
- Sep 19b (14:47): 63 niches → 46 INSERTED  
- **Sep 19 evening**: 360 podcasts (fresh categories) → **0 INSERTED** — ALL 73 unique emails already in DB. Fresh hobby pool now SATURATED.

**⚠️ CURRENT STATE (Sep 19): All podcast RSS methods are now saturated.** Standard rotation, targeted sweep, and fresh hobby categories all return 0 inserts. HN+GitHub commit email extraction is now the **ONLY confirmed net-new channel** (27 leads in Sep 19 session). See `general-scout-methodology` for full channel viability assessment.

## OR Notary Full-Dataset vs High-Offset Sweep

Two approaches for Socrata licensing datasets:

1. **High-offset sweep** (`general_scout_str_sweep_sep16.py`): Checks only last batch (offset=max_offset). Misses records between last scrape and end of dataset.
2. **Full-dataset sweep** (`or_notary_full_sweep_sep16.py`): Checks ALL records, applies guards, inserts only new ones.

**PROVED (Sep 16 2026):**
- High-offset only on OR notary (offset 1500): **0 new leads**
- Full-dataset sweep (187 records): **1 new lead** (Stacey Shaw / stacesha@gmail.com)

**When to use full-dataset sweep:** Small-to-medium datasets (< 5000 records) where high-offset sweep yields 0 but DB has fewer rows than expected.

## DB Connection Details

| Parameter | Value |
|-----------|-------|
| Host | 100.118.53.47 |
| Port | 5432 |
| User (memory_writer) | Writer2026X |
| User (successbrian) | Succe55Brian!2026 |
| DB | ecosystem_central |
| Table | lead_scraper.oliabo_leads |

**Critical:** `psql -h /var/run/postgresql` fails. Always use `PGPASSWORD=... psql -h 100.118.53.47 -p 5432 -U successbrian -d ecosystem_central` (Sep 16: confirmed successbrian works over network; memory_writer does not).

**Script DB Cred Patch:** If a production script has hardcoded `memory_writer/Writer2026X` DB credentials and fails to connect over the network, patch it to use `successbrian/Succe55Brian!2026`. Verify with: (1) `python3 -c "import ast; ast.parse(open('script.py').read())"`, (2) DB connection test, (3) trigger test. See `references/patched-db-creds-verification.md`.

**RBAC:** successbrian has INSERT/SELECT/UPDATE only (no DELETE). Cleanup requires memory_writer over TCP.

## Production Run Report
See `references/session-2026-09-16-production-report.md` for the full Sep 16 2026 production run results: 40 new leads (39 podcast-RSS + 1 licensing-board), with per-method quality verification.

**Also see `references/gs-hn-github-connection-retry.md` (under general-scout-methodology) for the DB connection retry pattern required for any long-running scout script — without it, SSL drops kill the entire run.**

**Sep 17 2026 session results:**
- Fresh niche podcast sweep (wedding, food, crafts — 20 iTunes terms): **14 new leads** — new categories not in existing 13K+ pool
- Targeted RE/contractor sweep (98 terms): **0 new inserts** (all 138 unique emails already in DB — pool exhausted by Sep 16)
- STR/licensing board re-sweep: **0 new leads** (64 source URLs already covered with 535K+ records)

**Sep 18 2026 session results:**
- Fresh category podcast RSS (edu-health, 10 niches): **3 INSERTED** but all show/podcast names (quality flagged) — fresh category still yields but quality is poor
- TX CATECH targeted scrape (4 datasets, 30K personal emails): **1 INSERTED** (FIRASATH MIRZA, info.kkms@gmail.com)
- MO contractors (26 rows): **0 INSERTED** (exhausted)
- **Saturation CONFIRMED**: Both podcast RSS and licensing board pools near-total depletion by Sep 18 morning. Fresh categories now yield 0-3 leads per session, mostly low quality.

**Sep 17 key finding — when rotation exhausts a niche, switch to DIFFERENT categories, not just different terms:**
- RE/contractor podcast terms: all deduped against existing 13K+ leads
- Fresh creative/personal service niches (wedding, food, crafts): yielded 14 new leads because these categories were NOT in the existing pool
- **Lesson:** The dedup wall is per-NICHE, not per-word. Rotating terms within an exhausted niche hits the wall. Choosing brand-new categories breaks through it.

**Verification pattern (ad-hoc, Sep 17):** Before running a full scrape, verify guard functions against test cases using inline import:
```python
import importlib.util
spec = importlib.util.spec_from_file_location("mod", "/path/to/script.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
# Test: mod.BUSINESS_NAME_RE.search(name), mod.is_person_name(name), mod.is_personal_email(email)
```
See `references/session-2026-09-17-verification.md` for full verification report.

## Verification Pattern (Run After Every Production Scrape)

```sql
-- 1. New inserts by source
SELECT source, COUNT(*) FROM lead_scraper.oliabo_leads
WHERE created_at >= NOW() - INTERVAL '3 hours' GROUP BY source;

-- 2. Business-name/role leaks in recent inserts
SELECT full_name, email FROM lead_scraper.oliabo_leads
WHERE created_at >= NOW() - INTERVAL '3 hours' AND source LIKE 'general-scout%'
AND (full_name ~* '(LLC|INC|CORP|LTD|LLP|COMPANY|CO\b|P\.?C\.?|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES)'
OR email ~* '(^|@)(info|admin|support|contact|sales|noreply|podcast|host|editor|producer|booking)@');

-- 3. Invalid email format check
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE created_at >= NOW() - INTERVAL '3 hours' AND source LIKE 'general-scout%'
AND email !~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$';
```

## Guard Stack (All Production Scripts)

1. **Script** `_is_business_name()` — regex on full_name (legal suffixes + org keywords + &)
2. **Script** `_is_person_name()` — positive gate (2-6 tokens, no digits, no acronyms, no stopwords)
3. **Script** `_valid_email()` — role prefix + relay domain + bad TLD blocklist
4. **DB trigger** `guard_oliabo_leads_insert()` — final guard at INSERT time
5. **Dedup** unique(full_name,email) + cross-join(email→different_name)
6. **Credential strip** — ALL person-name checks run on `clean_name_for_check(name)` which strips PT/DPT/PhD/RN/MS/etc. before validation. Without this, solo practitioners with credentials are silently rejected. See `general-scout-podcast-rss-method` for the pattern.
