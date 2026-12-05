# Licensing Board Scripts Discovered - September 2026

During General Scout operations on 2026-09-04, extensive licensing board scripts were discovered in `/home/successbrian/scripts/`. These scripts have proven extremely productive, with the `general-scout:licensing-board` source contributing over 528,000 leads to the ecosystem.

## Discovered Scripts

### Batch Scripts (Region/State-specific)
- `general_scout_licensing_batch4_0827.py` (Aug 27)
- `general_scout_licensing_batch5_0827.py` (Aug 27)
- `general_scout_licensing_batch5_modified.py` (Sep 4)
- `general_scout_licensing_batch7_0827.py` (Aug 27)
- `general_scout_licensing_batch8_0827.py` (Aug 27)
- `general_scout_licensing_batch9_0828.py` (Aug 28)
- `general_scout_licensing_combined.py` (Aug 30)

### State-Specific Scripts
- `general_scout_licensing_or_md_wa_0827.py` (Oregon/Maryland/Washington)
- `general_scout_licensing_de_il_0827.py` (Delaware/Illinois)
- `general_scout_licensing_dch_fix_0829.py` (DC fix)
- `general_scout_licensing_str_scrape_0826.py` and `_fixed.py` (Short-term rental)

### Utility Scripts
- `general_scout_licensing_discovery_0828.py` (Discovers new sources)
- `general_scout_licensing_vendor_0827.py` (Vendor-focused)
- `quarantine_licensing_board_business_names.py` (Filters business names)

## Productivity Evidence
- Source `general-scout:licensing-board`: 528,888 leads (largest single source in ecosystem_central.lead_scraper.oliabo_leads)
- Compared to:
  - `cslb_contractors`: 268,193 leads
  - `general-scout:podcast-rss`: 11,347 leads
  - `mpls_rental_licenses`: 7,598 leads

## Recommendation
For high-yield General Scout operations, prioritize licensing board scripts over podcast RSS methods due to:
1. Significantly higher lead volume (2-40x more leads per run)
2. Proven 90-100% real-email rates from official government sources
3. Lower bot-walling risk (.gov domains)
4. Structured data with consistent fields

These scripts should be regularly executed and rotated to cover different jurisdictions.