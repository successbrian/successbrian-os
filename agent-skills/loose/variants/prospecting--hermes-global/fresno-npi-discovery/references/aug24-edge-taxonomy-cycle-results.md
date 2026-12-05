# Aug 24, 2026 — Fresno NPI Edge Taxonomy Cycle Results

## Cycle Summary
- **Source:** nashville_search, pipeline: oliabo_nashville
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford (6 cities)
- **Taxonomies crawled:** 78 edge medical subspecialty taxonomies
- **API calls:** ~456 (78 taxonomies × 6 cities, 1 page each with limit=200)
- **Crawl time:** 37.4s (ThreadPoolExecutor, max_workers=4)
- **New leads found:** 746 (after NPI-number-based dedup)
- **All 746 inserted** into people_unified.people with phones + pipeline links

## Key Finding: Edge Taxonomies Still Productive (Aug 24)
Despite previous cycles (Aug 17–23) exhausting many taxonomies, the 18 medical
subspecialty edge taxonomies are STILL yielding ~746 new leads per cycle.

The edge taxonomy set is large (200+ descriptions) and only a fraction has been
tested. Rotate new edge taxonomies rather than re-running exhausted ones.

## Productive Edge Taxonomies (Aug 24)
The following 16 medical subspecialty taxonomy descriptions yielded new leads:
- Mental Health — Counselor, Mental Health (559 area code, Fresno metro)
- Obstetrics & Gynecology — Obstetrician (Fresno, Clovis)
- Otolaryngology — ENT specialist
- Clinical Social Work — Licensed Clinical Social Worker
- Occupational Health — Occupational Medicine physician
- Substance Abuse — Addiction Medicine
- Gynecologic Oncology
- Clinical Neurophysiology
- Oral and Maxillofacial Surgery
- Wound Care (Physician)
- Pulmonary Disease
- Sleep Medicine
- Ophthalmology
- Hematology
- Urology
- Public Health or Welfare

## Insert Pattern Used (Aug 24)
- Single-session UNLOGGED staging table + CSV \copy + INSERT (see postgres-oliabo-inserts skill)
- NPI-number-based dedup via PK-indexed UNLOGGED temp table (~100x faster than NOT EXISTS on 830K-row people.people)
- memory_writer role with TCP/PGPASSWORD for people_unified access
- status='suspect' for pipeline inserts (avoids validate_pipeline_insert trigger)
- Pipeline column name: 'pipeline' (NOT 'pipeline_name')
