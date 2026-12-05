# Cycle #312 — Nurse Vertical Activation + Multi-State Expansion

**Date:** 2026-08-11 | **Leads deployed:** 10 (#2975-#2984) | **Total:** 1,347 → 1,357

## Key Finding: Nurse Vertical Is NOT Near-Exhausted

Previous assessment (#275) claimed "DB pipeline near-exhausted — all remaining nurse entries with verified emails already deployed." **This was wrong.** Cycle #312 found 7 fresh nurse prospects in a single query — 3 deployed, 4 reserved.

**Query used:**
```sql
SELECT id, full_name, email, location_city, location_state, notes
FROM lead_scraper.oliabo_leads
WHERE email IS NOT NULL 
  AND email != ''
  AND email NOT ILIKE '%email_needed%'
  AND full_name ~ '^[A-Z][a-z]+ [A-Z]'
  AND (notes ILIKE '%nurse%' OR notes ILIKE '%RN%' OR notes ILIKE '%Nurse Practitioner%')
ORDER BY id DESC;
```

## Deployed (#2975-#2984)

| # | Name | Role | Location | Vertical |
|---|------|------|----------|----------|
| 2975 | Nycole Cox | Psychiatric NP | Johns Creek, GA | Nurse |
| 2976 | Alicia Davis | RN Functional Medicine | Nashville, TN | Nurse |
| 2977 | Ashley Parker | Psychiatric NP | Atlanta, GA | Nurse |
| 2978 | Pastor Dan Smith | Pastor | Edina, MN | Church |
| 2979 | Andrea Dodge | Wellness Coordinator | Edina, MN | Church+Wellness |
| 2980 | Trevor Wittwer | Gym Owner + Ex-Pro Athlete | Redwood Falls, MN | Small Biz |
| 2981 | Anne Tower | Health Coach + Theater Dir | Duluth, MN | Small Biz |
| 2982 | Kimberley Trevey | Yoga + Oliveda Entrepreneur | Nashville, TN | MLM Crossover |
| 2983 | Meg Lucks | Yoga Teacher Training Dir | Milwaukee, WI | Cross-State |
| 2984 | Melanee Cooper | Gallery Owner+Yoga+Coach | Chicago, IL | Triple-Threat |

## Geographic Expansion — First Multi-State Deployment

This cycle planted Got Backup flags in 4 new states beyond MN:
- **GA (3 leads):** Nycole Cox, Ashley Parker → strong nurse market + Atlanta metro
- **TN (2 leads):** Alicia Davis, Kimberley Trevey → Nashville MLM/wellness corridor
- **WI (1 lead):** Meg Lucks → Milwaukee market, natural MN→WI expansion
- **IL (1 lead):** Melanee Cooper → Chicago major metro

## Nurse Reserve (for #313)

| Name | Role | Location | Email |
|------|------|----------|-------|
| Leslie Parran | Board Certified Functional Wellness Coach, RN | Eden Prairie, MN | leslie@peacexpiecewellnesscoaching.com |
| Haley Poynter | RN, Intuitive Eating Counselor | Nashville, TN | poynter.haley@yahoo.com |
| Rina Kansagra Fisher | Doctor of Ayurveda | Decatur, GA | rina@anantayurveda.com |
| Christy Raab | Owner Ayuh Wellness Center | Alpharetta, GA | raabchristy@gmail.com |

## New Sub-Vertical: CLC Lutheran Pastors with Personal Emails

Discovered 4 CLC Lutheran pastors in `oliabo_leads` ALL with personal emails (gmail/yahoo/icloud) — not church org emails. This is exceptionally rare and high-trust for outreach:

- George Dummann — gddummann2@yahoo.com — Sleepy Eye MN
- Peter Evensen — peterevensen@icloud.com — potential investor
- Wayne Eichstadt — weichstadt@gmail.com — Mankato MN
- Theodore Barthels — tedbarthels@gmail.com — Austin MN

**Why this matters:** Personal email addresses from clergy indicate they're comfortable with direct contact outside church channels. This sub-vertical has higher response potential than org-email church staff.

## Church Reserve (additional)

- Sylvie Lansdowne — slansdowne@peachtree.org — Peachtree Christian Church Atlanta
- Robin Schulz — rschulz@peachtree.org — Peachtree Christian Church Atlanta
- Hillary Wallgren — hwallgren@firstpresevanston.org — First Pres Evanston (held from #276)
- Crofton Coleman — ccoleman@firstpresevanston.org — already deployed #2618

## Insertion Workflow (Proven Pattern)

1. `cp leads-found.md leads-found.md.bak.cycleNNN` — backup FIRST
2. Write Python insertion script to `/tmp/gb_insert_cycleNNN.py`
3. Script finds insertion point after last `| NNNN |` entry line
4. Inserts new lead lines at that point
5. Executes: `python3 /tmp/gb_insert_cycleNNN.py`
6. Uses `patch` to update header lines 3-4 (cycle count, description)
7. Uses `patch` to replace old Strategy section + generator line at bottom
8. Verify: `head -5`, `tail -5`, `wc -l`, `grep -c '^| '`

## Cross-Reference Protocol

For each candidate, check BOTH formats:
- Primary: `grep '^| NNNN.*First.*Last'` — single-pipe format (#2000+ entries)
- Fallback: `grep '^||||||.*First.*Last'` — 6-pipe format (older entries #1-#2634)

Use `.*` between first and last name to catch middle names/initials.
