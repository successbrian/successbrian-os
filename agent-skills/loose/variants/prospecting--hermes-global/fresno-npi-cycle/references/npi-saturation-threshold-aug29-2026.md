# NPI Saturation Threshold — Aug 29, 2026

## Saturation Detection Rule (Verified)

When an NPI taxonomy query cycle returns **99%+ duplicate rate**, the taxonomy is
considered **saturated** for the queried cities. No further queries to that
taxonomy+city combination will yield new leads.

| Dup Rate | Action |
|----------:|--------|
| < 90% | Continue querying — high yield expected |
| 90-98% | Querying extended-radius cities + skip pages may still yield |
| 99-99.9% | Query only under-crawled extended-radius cities |
| >= 99.9% (0 new from 200+ fetches) | **Saturated** — stop querying this taxonomy, move to next |

## Aug 29, 2026 Verification

### Wellness Taxonomies (10 taxonomies × 26 cities × 2 skip pages = 520 API calls)
| Metric | Value | Assessment |
|--------|------:|:-----------|
| Total fetched | 1,090 | |
| New leads | 7 | **99.4% saturation** |
| Dup rate | 99.4% | **Saturated** — stop |

Wellness taxonomies tested: clinical social worker, marriage and family therapist,
mental health counselor, school psychologist, rehabilitation counselor,
community health worker, home health aide, massage therapist, acupuncturist,
dietary manager.

### Edge Taxonomies (12 taxonomies × 26 cities × 2 skip pages = 520 API calls)
| Metric | Value | Assessment |
|--------|------:|:-----------|
| Total fetched | 4,235 | |
| New leads | 1,044 | 75.4% saturation |
| Dup rate | 75.4% | **Still yielding** — but barely |

Edge taxonomies tested: Family Medicine, Internal Medicine, Critical Care Medicine,
Preventive Medicine, Addiction Medicine, Neonatal-Perinatal Medicine, Geriatric Medicine,
Clinical Social Work, Adolescent Medicine, Palliative Care, Hospital Medicine,
Allergy and Immunology.

**Key insight:** When NPI wellness taxonomies hit 99.4% saturation, edge taxonomies
at 75.4% still yield but with rapidly diminishing returns. The primary yielders in
edge taxonomies were optometrist (144 new) and counselor (across all cities).

## Pivot Decision Matrix

| Condition | Pivot To |
|-----------|----------|
| Wellness taxonomies >99% saturated | Edge taxonomies (Family Medicine, Internal Medicine) |
| Edge taxonomies >75% saturated | Under-crawled extended-radius cities (Porterville, Reedley, Sanger) |
| All NPI >99% saturated (all cities) | Orphan reconciliation (Pattern B) — highest yield |
| Orphan reconciliation <5K remaining | Web cURL on business sites + FindYourTrainer JSON-LD |
| All sources exhausted | Phone outreach on existing leads (87,782 with email, 18,576 with phone) |

## Aug 29, 2026 Pipeline State

| Metric | Value |
|--------|------:|
| oliabo_nashville pipeline (CA total) | 876,396 |
| With primary_email | 87,782 (10.0%) |
| With whatsapp (phone) | 18,576 (2.1%) |
| Remaining orphans (no pipeline link) | 1,256 |
| NPI-sourced leads (all) | ~139,000 (source LIKE 'nashville_search') |
