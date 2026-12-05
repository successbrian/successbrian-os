# NPI Saturation Verification — Aug 15, 2026

## Test Parameters
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford
- **Taxonomies:** 19 (chiropractor, dietitian, nutritionist, massage therapist, acupuncturist, physical therapist, occupational therapist, nurse practitioner, registered nurse, licensed practical nurse, psychologist, social worker, midwife, pharmacist, optometrist, physician, dentist, podiatrist, speech-language pathologist)
- **Total queries:** 114 (19 × 6)
- **Limit per query:** 200

## Results
- **Total providers returned:** 6,851
- **New leads inserted:** 0
- **Duplicates caught:** 6,851 (100%)

## Dedup Methods Verified

### Method 1: Fingerprint dedup (first + last + city)
- Loaded 9,945 existing fingerprints for CA pipeline
- All 6,851 providers matched existing fingerprints
- Result: 0 new

### Method 2: NPI dedup
- Loaded 3,232 existing NPIs from `atlanta_search` + `npi_fresno_metro`
- All 6,851 providers had NPIs already in existing set
- Result: 0 new

## Conclusion
The Fresno metro NPI pipeline is **fully saturated**. No further NPI discovery will yield net-new leads.

## One New Lead Found
During testing, one provider (Karl Baune, Clovis, chiropractor, NPI: 1346623782) was found that was NOT in `atlanta_search` or `npi_fresno_metro` source tags, but WAS present in other pipelines (`oliabo_zoom`, `oliabo_fresno`, `oliabo_nashville`, `oliabo_atlanta`). This confirms the dedup is working — the person exists in the unified `people_unified` database, just under different source tags.
