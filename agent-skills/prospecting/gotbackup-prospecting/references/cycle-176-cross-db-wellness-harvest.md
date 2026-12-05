# Cycle #176 — Cross-DB Wellness Harvest (2026-08-08)

First cycle to harvest from BOTH `oliabo_edina_leads` AND `oliabo_leads` tables simultaneously.

## New Source: `oliabo_leads` Table

Previously untapped for Got Backup. Schema:
```
people_unified.public.oliabo_leads
  id, city, full_name, email, phone, location_city, location_state,
  source, source_url, notes, search_keywords, status, quality_score,
  metadata (jsonb), discovered_at, last_processed_by, msv_data (jsonb),
  enriched_at, msv_phones, msv_relatives, msv_addresses, msv_error
```

**Key discovery:** 14 rows have wellness-related emails. Query to find them:
```sql
SELECT id, full_name, email, location_city, notes, search_keywords
FROM oliabo_leads
WHERE email IS NOT NULL AND email != ''
ORDER BY quality_score DESC NULLS LAST;
```

**MN-based wellness leads with emails found:**
- Byron Jacobson (Massage Therapist, St Louis Park, 44 yrs experience)
- Brenda Higgins (Chiropractor, Edina, 20+ yrs)
- Brooke Toftoy (Yoga Instructor — Holy Yoga, Edina)
- Fernanda Matsuda (Dietitian/Nutritionist, Eden Prairie)
- Melissa Schoeller (Yoga Instructor, Minnetonka)
- David MacGillivray (Acupuncturist, St Louis Park)
- Van Nguyen (Acupuncturist, St Louis Park)
- Karin Dent (Health Coach, Golden Valley)
- Tess Slagle, Lenora Lemke (ALREADY DEPLOYED #1794, #1799)

**Non-MN leads (lower priority, skip for now):**
- Alyssa Burnison (Sioux Falls SD), Shelly Asplin (Omaha NE), Jen Dewall (West Des Moines IA), Erin Hulse (Omaha NE)

## Cross-DB Harvest Pattern

Cycle #176 deployed 10 total:
- 6 from `oliabo_edina_leads` (IDs 102, 106, 110, 111, 113, 114)
- 4 from `oliabo_leads` (IDs 183, 184, 186, 191)

**Cross-reference technique (unchanged):** Batch grep before deploying. All 14 candidates from both tables were fresh (none previously deployed). The 4 candidates with count=1 were mentioned only in the Cycle #175 "Held for #176" section, not as deployed entries.

## Pitfall: Python Insertion Script Forgot Cycle Summary (AGAIN)

Same as Cycle #171. The insertion script defined `cycle_summary` but never wrote it to the file. Fixed with a follow-up script that appended the cycle summary after the last deployed lead. **Double-check the Python script includes the cycle summary append step before running.**

## Wellness Vertical Pipeline Status After #176

- Combined wellness total: 20/50+ deployed
- `oliabo_edina_leads`: 50 rows, 16 deployed (IDs 99-114 with emails)
- `oliabo_leads`: 71 rows, ~10 MN wellness with emails, 4 deployed
- Remaining Grade A wellness leads with emails: ~10-15 from both tables combined
- Psychology Today: 397 leads (unchanged — no PT scraping this cycle)
