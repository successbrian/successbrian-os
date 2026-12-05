# Aug 10, 2026 — Atlanta→Fresno NPI Cycle

## Session Summary
- **Scout:** oliabo-atlanta
- **Target:** Dream Big Fresno, Aug 15, 2026
- **Territory:** Fresno metro + 75-mile radius (Fresno, Clovis, Madera, Visalia, Tulare, Hanford + 19 extended towns)
- **Pipeline:** oliabo_atlanta
- **Source:** atlanta_search
- **New leads inserted:** 2,526
- **Discovery method:** NPI Registry API only (SearXNG returned 0 actionable leads)

## Execution Details

### NPI Queries
- 96 queries executed (16 taxonomies × 6 primary cities)
- All 96 queries succeeded (no JSON decode failures)
- Rate limit: 0.3s delay between requests
- Runtime: ~2 minutes

### Taxonomies Queried
chiropractor, nutritionist, dietitian, massage therapist, acupuncturist, physical therapist, occupational therapist, nurse practitioner, registered nurse, dentist, pharmacist, psychologist, social worker, midwife, optometrist, physician

### Extended City Whitelist (25 towns)
Primary: Fresno, Clovis, Madera, Visalia, Tulare, Hanford
Extended: Orange Cove, Lemoore, Coalinga, Sanger, Corcoran, Chowchilla, Porterville, Exeter, Dinuba, Woodlake, Kerman, Reynolds, Three Rivers, Lindsay, Parlier, Fowler, Kingsburg, Selma, Farmersville, Cutler

### Insert Results
- People insert attempted: 2,526
- Phones inserted: 2,522
- Pipeline links created: 1 (most leads already linked from prior cycles)
- Total atlanta_search in oliabo_atlanta after cycle: 12,850
- Zero duplicates detected
- Zero unlinked CA people after cycle

### Data Quality
- All names normalized from ALL CAPS to title case
- LOCATION address filtering applied (excluded out-of-area providers)
- City names normalized to title case
- Source tag: atlanta_search
- Pipeline tag: oliabo_atlanta
- State: CA for all leads

### Pipeline Counts After Cycle
| City | Total | With Email | High Score (≥50) |
|------|-------|------------|------------------|
| Fresno | 3,733 | 229 | 1,820 |
| Clovis | 819 | 50 | 570 |
| Madera | 495 | 9 | 408 |
| Visalia | 1,041 | 9 | 809 |
| Tulare | 322 | 2 | 257 |
| Hanford | 470 | 7 | 353 |
| **Total** | **12,850** | **289** | **4,270** |

### Top Occupations
Social Worker: 709, Dentist: 525, Nurse Practitioner: 481, Physical Therapist: 386, Optometrist: 283, Occupational Therapist: 231, Massage Therapist: 88, Registered Nurse: 89, Pharmacist: 3

### Wellness/MLM Count
385 leads with wellness/MLM keywords in occupation

### A2A Hub Delivery
- altair: delivered (queue)
- meghan-alpha: delivered (queue)
- Message format: top-level `from`, `to`, `message` params (NOT `sender` or nested `payload`)

## Key Learnings

1. **Cross-city NPI discovery is reliable**: oliabo-atlanta can successfully discover Fresno leads via NPI API. No geographic restriction on the API side.

2. **SearXNG fails for Fresno wellness/MLM**: Web search returned generic/non-local results. NPI is the only productive source for this cycle.

3. **Chunk size 50 confirmed**: Full-column people.people INSERTs work reliably at 50 rows per chunk.

4. **Extended city whitelist is essential**: Without filtering against the 25-town whitelist, NPI returns providers from outside the target market area.

5. **Pipeline reconciliation**: Most newly discovered leads already had pipeline entries from prior cycles. The reconciliation/linking step recovered unlinked records.

6. **Phone-only leads**: NPI returns zero emails. These leads need MSV/enrichment for contact emails before outreach.

7. **A2A message format**: `from` param (camelCase) + `message` as JSON string works. `sender` causes -32001 error.

## Pitfalls Encountered
- None critical. All 96 NPI queries succeeded.
- SearXNG returned no actionable local leads (expected per skill docs).
- A2A hub required `from` not `sender` (already documented in skill).
