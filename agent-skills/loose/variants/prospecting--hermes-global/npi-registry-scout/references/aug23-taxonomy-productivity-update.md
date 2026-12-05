# Aug 23, 2026 — Extended Taxonomy Productivity Update

## Summary

After the core 17 taxonomies and first-wave EDGE_BATCH_1/2 (90+ taxonomies) were saturated, 12 **secondary extended taxonomies** were tested on Aug 23, 2026. This proved NPI discovery is **near-saturated, not fully saturated** — 44 new providers found.

## Productive Secondary Taxonomies (Aug 23)

| Taxonomy | New Found | Pages Tested |
|----------|-----------|-------------|
| Family Medicine | 29 | 3 |
| Geriatric Psychiatry | 7 | 3 |
| Psychologist | 7 | 2 |
| Preventive Medicine | 1 | 2 |

**Total: 44 new providers** across 6 Fresno metro cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford).

## Key Finding: Taxonomy Description Precision

The Aug 23 v3 cycle tried `Physician, Family` → 0 new.
The Aug 23 v8 cycle tried `Family Medicine` → 29 new.

The NPI API normalizes different taxonomy description strings to different taxonomy codes. Using the exact NPI taxonomy description is critical:
- ✅ `Family Medicine` → yields new providers
- ❌ `Physician, Family` → returns 0 new (matches already-saturated physician taxonomy)
- ✅ `Geriatric Psychiatry` → yields new providers
- ✅ `Psychologist` → yields new providers
- ✅ `Preventive Medicine` → yields new providers

## Full Extended Taxonomy List to Try (200+ total)

### Core (17 — saturated)
chiropractor, nutritionist, dietitian, massage therapist, acupuncturist, physical therapist, occupational therapist, nurse practitioner, registered nurse, dentist, pharmacist, psychologist, social worker, midwife, optometrist, physician

### First-Wave Edge (60+ — mostly saturated)
clinical social worker, marriage and family therapist, mental health counselor, addiction medicine, preventive medicine, geriatric medicine, sports medicine, family medicine, internal medicine, pediatrics, obstetrics, community health, behavioral medicine, school psychologist, emergency medicine, endocrinologist, dermatologist, neurologist, auditory, speech-language pathologist, rehabilitation counselor, home health aide, occupational medicine, health educator, nutritional medicine, integrative medicine, lifestyle medicine, pediatric medicine, clinical medicine, hospitalist, palliative care, critical care medicine, pain medicine, geriatric physician, medical genetics, transplant medicine, neonatal physician, substance abuse counselor, psychotherapist, clinical psychologist, hearing instrument specialist, school counselor, medical physicist, radiation oncologist, allergist, immunologist, gastroenterologist, cardiologist, orthopedic surgeon, plastic surgeon, family dentist, oral surgeon, periodontist, endodontist, orthodontist, clinical social work, clinical pharmacist, dental hygienist, dental therapist, podiatric physician, optometric physician, respiratory therapist, nuclear medicine technologist, radiation therapist, medical laboratory scientist, psychiatric technician

### Secondary Extended (12 — 4 productive as of Aug 23)
- ✅ `Family Medicine` — 29 new
- ✅ `Geriatric Psychiatry` — 7 new
- ✅ `Psychologist` — 7 new
- ✅ `Preventive Medicine` — 1 new
- Clinical Social Worker — 0 new (saturated)
- Addiction Medicine — 0 new (saturated)
- Acupuncturist — 0 new (saturated)
- Marriage and Family Therapist — 0 new (saturated)
- Professional Counselor — 0 new (saturated)
- Mental Health Counselor — 0 new (saturated)
- Substance Abuse Counselor — 0 new (saturated)
- Child and Adolescent Psychiatrist — 0 new (saturated)

### Tertiary Extended (candidates for next rotation)
- Psychiatric and Mental Health Nurse Practitioner
- Clinical Nurse Specialist
- Nurse Anesthetist
- Nurse Midwife
- Podiatrist, Preventive
- Podiatrist, Surgical
- Chiropodist
- Dentist, Dental Public Health
- Dentist, Pediatric
- Dentist, Specialty
- Advanced Dental Hygiene Therapist
- Psychiatric-Mental Health Clinical Nurse Specialist
- Psychiatric-Mental Health Nurse Practitioner
- Mental Health and Substance Abuse Social Workers
- School Social Worker
- Healthcare Social Worker
- Medical Social Worker
- Clinical Alcohol and Drug Counselor
- Clinical Professional Counselor
- Marriage and Family Therapist, Licensed
- Mental Health Counselor, Licensed
- Psychometrician
- School Psychologist
- Educational Psychologist
- Rehabilitation Counselor
- Cardiovascular Disease (Physician)
- Pulmonary Disease (Physician)
- Critical Care Medicine (Physician)
- Hospice and Palliative Medicine (Physician)
- Sleep Medicine (Physician)
- Sports Medicine (Physician)
- Undersea and Hyperbaric Medicine (Physician)
- Transplant Medicine (Physician)
- Geriatric Medicine (Physician)
- Adolescent Medicine (Physician)
- Addiction Medicine (Physician)
- Aerospace Medicine (Physician)
- Occupational Medicine (Physician)
- Public Health or Welfare (Physician)
- Preventive Medicine (Physician)
- Neurological Surgery (Physician)
- Physical Medicine and Rehabilitation (Physician)
- Plastic Surgery (Physician)
- Plastic Surgery Within Oral Surgery (Physician)
- Surgical Dentist
- Oral and Maxillofacial Surgery (Physician)
- Oral and Maxillofacial Surgery (Dentist)

## Saturation Strategy

1. Run core 17 taxonomies → expect 0 new if pipeline >100K
2. Run first-wave edge (EDGE_BATCH_1/2) → expect 0 new if pipeline >100K
3. Run secondary extended (Family Medicine, Geriatric Psychiatry, Psychologist, Preventive Medicine) → ~44 new
4. Test pages 2-3 of productive secondary taxonomies → 0 new (page 1 captures all remaining)
5. Rotate to tertiary extended taxonomies → unknown yield
6. Stop when a full batch of 12+ returns 0 new across all 6 cities

## Rate Limiting

- NPI API allows ~1,000 queries/day per IP
- Each city × taxonomy × page = 1 query
- 12 secondary taxonomies × 6 cities × 3 pages = 216 queries ≈ 3.5 minutes
- Use 0.3s delay between requests
- Use `MAX_PAGES=3` cap to prevent indefinite pagination
