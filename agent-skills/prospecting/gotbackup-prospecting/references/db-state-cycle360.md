# Cycle #360 — DB State & New Discoveries (Aug 12, 2026)

## Key Finding: enriched_leads real_estate Niche = Junk

The `lead_scraper.enriched_leads` table has 205 real_estate + 164 realtor leads — but nearly ALL are generic support/sales/info/proprietary emails, NOT real agents:

```
support@real.vg          (repeated 4x)
hey@bellhaven.org         (repeated 6x)
support@agentpavilion.com (repeated 5x)
support@signeasy.com      (multiple)
sales@signeasy.com        (multiple)
partnerships@signeasy.com (multiple)
Support@MaxaDesigns.com   (repeated 6x)
DMCAnotice@MLSGrid.com    (repeated 2x)
helpdesk@miborsupport.com (repeated 2x)
```

**These are software vendor support emails, not agent leads.** Quality scores are 3-8/100. The real_estate niche in enriched_leads is effectively useless for Got Backup prospecting.

## Key Finding: MLM/Wellness Pool is the Primary Remaining Source

The `public.oliabo_leads` table has **174+ named, undeployed leads** in the Wellness/MLM prospect category. These are real people with real personal emails (Yahoo, AOL, Gmail, Hotmail) — no generic business addresses. This pool represents ~17 more cycles at 10/cycle.

**Email quality assessment:**
- Gmail users (~30%): Highest digital engagement, social media amplifiers
- Yahoo users (~30%): Established professionals, email-responsive
- AOL users (~20%): Veteran networkers with deep Rolodexes
- Hotmail/other (~20%): Mixed

## Email Cross-Reference Dedup Workflow (NEW)

The most reliable way to avoid deploying duplicates across cycles:

```bash
# Step 1: Extract ALL deployed emails from leads-found.md
grep -oP '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' \
  /home/successbrian/gotbackup-agent-output/leads-found.md | \
  sort -u > /tmp/deployed_emails.txt

# Step 2: Query DB for candidate leads
psql -h /var/run/postgresql -U successbrian -d lead_scraper -t -c "
SELECT id, first_name, last_name, email, taxonomy_description
FROM public.oliabo_leads WHERE email IS NOT NULL AND email != ''
AND taxonomy_description IS NOT NULL AND taxonomy_description != ''
" > /tmp/candidates.txt

# Step 3: Cross-reference in Python
deployed = set(open('/tmp/deployed_emails.txt').read().splitlines())
for line in open('/tmp/candidates.txt'):
    email = extract_email(line)
    if email and email not in deployed:
        print("FRESH:", line)
```

This pattern avoids the `write_file` danger (file overwrite) and catches dupes that manual DB-ID tracking misses.

## Current DB State

| Source | Total | Deployed | Remaining | Quality |
|--------|-------|----------|-----------|---------|
| oliabo_leads (business/chamber/education) | ~100 | ~100 | ~0 | Depleted |
| oliabo_leads (MLM/Wellness named) | ~350 | ~176 | **~174** | 🟢 Good |
| oliabo_leads (Resident/Malaysia) | ~140 | 0 | 140 | 🔴 Junk |
| enriched_leads (real_estate/realtor) | 369 | ~100 | ~269 | 🔴 Junk (vendor emails) |
| enriched_leads (mlm) | 697 | ~697 | ~0 | Depleted |
| enriched_leads (lender/funding) | 605 | ~500 | ~105 | 🟡 Unknown |
| oliabo_edina_leads | ~40 | ~40 | ~0 | Depleted |
| people_unified.people.people | 205M+ | — | — | 🔴 Timeout blocked |

## Lead Numbering

- Last deployed: #3400-#3409 (Cycle #360)
- Total leads: 1,782
- Next cycle starts at: #3410

## people_unified Blocked — VACUUM ANALYZE Overdue

Every query against `people_unified.people.people` times out at 30s, even simple GROUP BY. The table has 205M+ rows. VACUUM ANALYZE has not been run in multiple shifts. Until this is resolved, all nurse/teacher/real-estate-agent queries are blocked.

**Workaround:** None currently. The two-step approach (query people.people first, then people.emails by ID list) also times out when scanning for specific occupations.
