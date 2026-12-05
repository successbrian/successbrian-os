# Jul 14 Cycle — Cross-City Contamination Detection

## Session: Jul 14, 2026 @ 09:03 UTC

### Pattern Observed

The `chicago_search` source (5,089 leads) appeared in the `oliabo_fresno` pipeline. This was caused by the Chicago scout's NPI crawl which captured providers across the Fresno metro area (same geographic overlap).

### Detection Query

```sql
-- Source breakdown for pipeline (must JOIN to people table - source lives there!)
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno' AND ppl.source != ''
GROUP BY ppl.source ORDER BY cnt DESC LIMIT 5;
```

### Top Sources Found

| Source | Count | Geographic Context |
|--------|-------|-------------------|
| `fresno_search` | 6,441 | Fresno-specific healthcare |
| `chicago_search` | 5,089 | ⚠️ Cross-city artifact |
| `irs990` | 3,477 | Nonprofit filers (national) |
| `npi_visalia` | 1,842 | Visalia metro (phone-only) |
| `npi_fresno` | 1,668 | Fresno metro (phone-only) |

### Origin

Chiago scout ran NPI queries for: `Fresno, Clovis, Madera, Visalia, Tulare, Hanford` with taxonomies: physician, NP, pharmacist, etc. The 5,089 Fresno-metro matches were tagged `chicago_search` instead of `fresno_search`.

### Resolution

The data is usable for prospecting but must be tracked separately. The effective Fresno-specific pipeline is ~19,735 without this artifact.

### Prevention Pattern

Each scout should verify their pipeline's top sources match expected cities:

```python
# After pipeline count query, always run source breakdown
src_result = pg_unix(f"""
    SELECT ppl.source, COUNT(*) as cnt
    FROM people.pipelines pl
    JOIN people.people ppl ON pl.person_id = ppl.id
    WHERE pl.pipeline = '{PIPELINE_NAME}' AND ppl.source != ''
    GROUP BY ppl.source ORDER BY cnt DESC LIMIT 5;
""")
```

### Notes

- Source column lives on `people.people`, NOT `people.pipelines`
- Cross-contamination happens when city scouts share geographic overlap
- Remediation: UPDATE source to city-appropriate tag OR track separately for attribution