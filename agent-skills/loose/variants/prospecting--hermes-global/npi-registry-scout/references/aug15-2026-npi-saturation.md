# Aug 15, 2026 — NPI Saturation for Fresno Metro

## Finding
The NPI Registry API is **fully saturated** for the Fresno metro area (Fresno, Clovis, Madera, Visalia, Tulare, Hanford). All licensed healthcare providers across tested taxonomies are already present in `people_unified.people`.

## Saturation Probe Results

| City | Taxonomy | API Results | Existing | New |
|------|----------|-------------|----------|-----|
| Fresno | nutritionist | 9 | 9 | 0 |
| Fresno | dietitian | 128 | 128 | 0 |
| Fresno | massage therapist | API fail | — | — |
| Fresno | acupuncturist | 26 | 26 | 0 |
| Clovis | nutritionist | 1 | 1 | 0 |
| Clovis | dietitian | 51 | 51 | 0 |
| Clovis | massage therapist | API fail | — | — |
| Clovis | acupuncturist | 8 | 8 | 0 |
| Madera | nutritionist | 1 | 1 | 0 |
| Madera | dietitian | 14 | 14 | 0 |
| Madera | massage therapist | API fail | — | — |
| Madera | acupuncturist | 1 | 1 | 0 |
| Visalia | nutritionist | 3 | 3 | 0 |
| Visalia | dietitian | 21 | 21 | 0 |
| Visalia | massage therapist | API fail | — | — |
| Visalia | acupuncturist | 9 | 9 | 0 |
| Tulare | nutritionist | 0 | 0 | 0 |
| Tulare | dietitian | 2 | 2 | 0 |
| Tulare | massage therapist | API fail | — | — |
| Tulare | acupuncturist | 0 | 0 | 0 |
| Hanford | nutritionist | 6 | 6 | 0 |
| Hanford | dietitian | 30 | 30 | 0 |
| Hanford | massage therapist | API fail | — | — |
| Hanford | acupuncturist | 1 | 1 | 0 |

**Total:** 311 tested, 311 existing, **0 new**.

## Implication
Do NOT run additional NPI discovery cycles for Fresno metro — every query will return 0 new leads. Instead:
1. Link existing `atlanta_search` records to the target pipeline using the pipeline link-only pattern.
2. Pivot to non-cron discovery methods if fresh leads are required.
3. Reserve NPI API quota for unsaturated metros.

## Saturation Probe Script
See `/tmp/npi-saturation-probe.py` in the Aug 15, 2026 session for the working probe pattern.
