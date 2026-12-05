# Session Reference — Aug 11–12, 2026 Atlanta Search Cycle

## Context
- Agent: oliabo-atlanta
- Event: Dream Big Fresno (Aug 15, 2026)
- Territory: Fresno metro + 75-mile radius (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
- Pipeline: oliabo_atlanta in people_unified

## Session Results

### NPI Discovery (Exhausted)
- Queries run: 6 cities × 6 wellness taxonomies = 36 queries, ~546 providers returned
- New inserts: 0
- Duplicates: 546 (100%)
- Taxonomies tested: chiropractor, dietitian, nutritionist, massage therapist, acupuncturist, physical therapist
- **Conclusion:** NPI discovery is fully exhausted for Fresno metro wellness providers.

### Web Supplemental Discovery
- SearXNG queries: 8
- Bing RSS queries: 3
- Directory URLs attempted: 3
- Total attempted inserts: 16
- Garbage removed: 13
- Legitimate retained: 3 (Wayne Harlan, Paul Watson, Yvette Mora — all Fresno, wellness)
- **Conclusion:** Web search for Fresno wellness leads returns high noise. Business headings dominate results.

### Final Pipeline State
- Total CA in oliabo_atlanta: 23,635
- Wellness/MLM CA: 791
- atlanta_search source count: 15,979 (after garbage cleanup)

## Garbage Removed (14 records)

| first_name | last_name | reason |
|------------|-----------|--------|
| Metropolitan | Fresno | business name |
| Madeira | Thread | product/craft term |
| Maras | Logo | business heading |
| Mara | Logo | business heading |
| Mara | Salvatrucha | non-person |
| Mara | Si | incomplete/fragment |
| Mara | Ms | title fragment |
| Sophie | Takes | verb fragment |
| Shop | All | business heading |
| Norwex | Catalogs | product term |
| Fresno | State | institution |
| Best | Therapy | business category |
| Fresno | Trainer | role word |
| Penn State | (earlier cycle) | institution |

## A2A Reporting
- Hub endpoint: http://100.118.196.66:18087
- Correct params: `from`, `to`, `message`
- Incorrect params: `sender`, `content`
- Reports delivered to: altair, meghan-alpha

## Cleanup SQL Used
```sql
DO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN SELECT id, first_name, last_name FROM people.people
             WHERE source = 'atlanta_search'
               AND (first_name IN ('Metropolitan','Madeira','Maras','Mara','Shop','Norwex','Fresno','Best')
                    OR last_name IN ('Thread','Logo','Salvatrucha','Si','Ms','Takes','All','Catalogs','State','Therapy','Trainer'))
    LOOP
        DELETE FROM people.pipelines WHERE person_id = r.id;
        DELETE FROM people.people WHERE id = r.id;
        RAISE NOTICE 'Deleted garbage: % % (id=%)', r.first_name, r.last_name, r.id;
    END LOOP;
END $$;
```

## Pivot Recommendation
Pipeline is mature. Recommend pivoting to enrichment (email/phone lookup for existing 23,635 leads) rather than continued discovery.
