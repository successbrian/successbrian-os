# Aug 30, 2026 — atlanta_search Fresno CA Cycle (962 Net-New)

**Cycle date:** 2026-08-30, ~01:00 UTC
**Agent:** oliabo-atlanta (host=K11-ALPHA)
**Event:** Dream Big Fresno (Aug 15, 2026)
**Pipeline:** `oliabo_atlanta` | **Source:** `atlanta_search`

## Pre-Flight State

| Metric | Value |
|--------|------:|
| `oliabo_atlanta` pipeline total | 878,675 |
| Existing `atlanta_search` NPIs loaded | 11,677 |
| Existing `atlanta_search` name+city combos | 19,101 |
| Orphan `atlanta_search` unlinked in Fresno metro | 6 |

## Discovery Method

**24 cities × 16 edge taxonomies × 3 skip pages = 1,152 parallel NPI queries**

Taxonomies (16 — extended from Aug 28's 10):
```
counselor, addiction counselor, mental health counselor,
school counselor, pastoral counselor, professional counselor,
marriage and family therapist, behavior analyst,
health educator, optometrist, audiologist, athletic trainer,
occupational therapist, speech-language pathologist,
podiatrist, physical therapist
```

## Results

| Metric | Value |
|--------|------:|
| Providers fetched | 6,118 |
| Deduped by NPI | 4,037 |
| Deduped by name+city | 1,119 |
| **Net new inserted** | **962** |
| Orphans linked | 6 |
| Pipeline total after | 879,637 |
| Fresno metro after | 782,334 |

## Script Bug Found and Fixed

The script `oliabo_atlanta_fresno_cycle_20260829.py` in the skill directory had a Python f-string syntax error on line 305:

```python
# BROKEN — nested f-string braces with .replace() call inside braces
f"""
... '{json.dumps({{"npi": p["npi"], "taxonomy": p["taxonomy"]}).replace("'", "''")}'::jsonb'
"""

# FIXED — compute JSON outside f-string, single braces
notes_json = json.dumps({"npi": p["npi"], "taxonomy": p["taxonomy"]}).replace("'", "''")
f"""... '{notes_json}'::jsonb'"""
```

The root cause: `{{` inside an f-string means a literal `{`, but the `.replace("'", "''")` call *inside* those braces was being parsed as part of the outer f-string expression, causing a mismatched parenthesis error. The workaround is to compute complex expressions (like `json.dumps()` with chained method calls) **outside** the f-string and reference a simple variable inside.

## Key Saturation Signal

After Aug 28's sweep, `atlanta_search` already had 11,677 NPIs and 19,101 name+city combos loaded. Despite this high prior coverage, the 16-taxonomy sweep still yielded **962 new leads** at 83% dup rate. The pipeline is becoming saturated but not exhausted — extended-radius cities and edge taxonomies continue to add incremental volume.

## A2A Delivery

Both altair and meghan-alpha received `sent: true`. agent_reports INSERT succeeded.

## Reference: Script Path

The corrected working script for this cycle is `/tmp/atlanta_fresno_npi_aug30.py`. The broken original at `skills/prospecting/oliabo-scout-cycle/scripts/oliabo_atlanta_fresno_cycle_20260829.py` should be replaced.
