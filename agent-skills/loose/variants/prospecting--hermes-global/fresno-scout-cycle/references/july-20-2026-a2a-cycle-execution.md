# July 20, 2026 — Fresno Scout Cycle Verified Metrics

## Cycle Execution Summary
- **Agent:** oliabo-fresno (formerly oliabo-nashville)
- **Heartbeat:** Sent successfully, status=active
- **Orchestrators notified:** altair, meghan-alpha (both received with `sent: true, delivery: queue`)
- **Messages found:** 0 (no directives received)

## Pipeline Metrics

| Metric | Value | Verification |
|--------|-------|--------------|
| Total Pipeline Leads | 117,598 | `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| Email Coverage (CA-only) | 57,027 | `WHERE pl.pipeline = 'oliabo_fresno' AND p.state = 'CA' AND p.primary_email IS NOT NULL` |
| Wellness/Health/Fitness Leads (CA-only) | 1,784 | `WHERE UPPER(p.state) IN ('CA') AND (occupation ILIKE '%wellness%' OR '%fitness%' OR '%health%' OR '%nutrition%' OR '%massage%' OR '%acupunct%')` |
| MLM Consultants (CA-only) | 8 | Complete query including all documented MLM brands (arbonne, scentsy, herbalife, etc.) |
| Prospects Tagged (lead_score ≥70, CA-only) | 144 | 123 nutritionists, 18 fitness trainers, 0 business owners |
| Out-of-State Contamination | 428 | States: TX(179), NM(167), TN(25), FL(15), OH(13), CO(12), IL(7), SD(6), GA(1) |

## Nashville Event Intel
- **No Dream Big Nashville event exists** in the database
- Nashville-related entries are BBQ/taco enrichment (Jul 9, 2026) — NOT Oliabo events
- **oliabo-nashville scout:** OFFLINE, 735 legacy leads (no active collection)

## August 15 Event Conflict
| Event | City | State | Notes |
|-------|------|-------|-------|
| Dream Big Fresno | Fresno | CA | TARGET — Joe Morton (COO) speaking |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | COMPETITOR — same day |

## Cross-Promo Threshold Status
- **Atlanta GA contamination:** 1 record (Kasey Swafford-Forrest, Registered Nurse)
- **Viability:** NOT viable — healthcare occupation, not wellness/MLM
- **Threshold:** Requires ≥10 wellness/fitness/MLM leads with ≥50% email coverage