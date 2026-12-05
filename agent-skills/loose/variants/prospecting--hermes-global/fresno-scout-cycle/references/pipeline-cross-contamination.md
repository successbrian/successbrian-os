# Pipeline Cross-Contamination: `chicago_search` in Fresno Pipeline

**Observed:** Jul 14, 2026 @ 06:09 UTC
**Pipeline:** `oliabo_fresno`
**Contaminant source:** `chicago_search` — 5,089 entries

## What Happened

The `oliabo_fresno` pipeline jumped from 17,057 to 24,824 (+7,767, +45.5%) in a single cycle. The source breakdown revealed a new entry: `chicago_search` with 5,089 leads. This source was NOT created by any Fresno scout — it originated from the Chicago scout's NPI crawl, which apparently queried Fresno metro cities alongside Chicago ones.

## Impact

- **Inflated pipeline count:** The Fresno pipeline appears 30% larger than it actually is (24,824 vs ~19,735 Fresno-specific)
- **False confidence:** A pipeline of 24,824 suggests robust lead generation, but 5,089 of those are not Fresno-specific
- **Email coverage dilution:** Real coverage is 37/19,735 (0.19%) not 37/24,824 (0.15%)
- **Source confusion:** Future queries filtering by `source = 'fresno_search'` miss the `chicago_search` leads entirely

## Detection

Query source distribution regularly during pipeline audits:

```sql
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno' AND ppl.source != ''
GROUP BY ppl.source ORDER BY cnt DESC;
```

An unexpected source from another city (e.g., `chicago_search`, `nashville_search`, `atlanta_search`) is a contamination signal.

## Mitigation

### Option A — Accept the artifact (recommended)
If the contaminated leads ARE Fresno-local people (they were found via NPI queries that searched Fresno metro cities), they're valid leads — just mislabeled. No cleanup needed. Track the contamination source for attribution.

### Option B — Update source labels
```sql
UPDATE people.people SET source = 'fresno_search' 
WHERE id IN (
    SELECT ppl.id FROM people.people ppl
    JOIN people.pipelines pl ON pl.person_id = ppl.id
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND ppl.source = 'chicago_search'
    AND ppl.city IN ('Fresno', 'Clovis', 'Madera', 'Visalia', 'Tulare', 'Hanford')
);
```

### Option C — Flag for orchestrator
Send a subtype field in the cycle report noting the contamination, so the orchestrator (altair/meghan-alpha) can decide whether to merge or quarantine.

## Prevention

- Scouts should prefix their NPI source labels with their city code consistently (e.g., `fresno_npi`, `chicago_npi`)
- Cross-city scout cycle scripts should check `rpc.discover` for overlapping pipeline source names and flag them
- Pipeline auditors should expect ±5% cross-city leakage as normal and only escalate above 10%

## Verification Query — Are Contaminated Leads Actually Local?

If a lead from another city's source (e.g., `chicago_search`) appears in your pipeline, verify whether they're actually local to your metro:

```sql
-- Check if chicago_search leads in Fresno pipeline are actually Fresno-local
SELECT COUNT(*) FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno' AND ppl.source = 'chicago_search'
  AND ppl.city IN ('Fresno', 'Clovis', 'Madera', 'Visalia', 'Tulare', 'Hanford');
```

**If count equals the contamination count, the leads ARE valid locals —** the source is mislabeled but the people are real. No cleanup required; just attribute correctly in reports.

**Jul 15, 2026 verification:** All 5,089 `chicago_search` leads in `oliabo_fresno` pipeline were verified as Fresno-local. Count matched exactly. These are valid leads for Dream Big Fresno — just need correct attribution in reports.

## Related

- `fresno-scout-cycle` SKILL.md — Pipeline Baseline section for latest readings
- `oliabo-search-cycle` — Shared scout framework
- `references/chicago-event-intel.md` — Chicago scout's pipeline data
