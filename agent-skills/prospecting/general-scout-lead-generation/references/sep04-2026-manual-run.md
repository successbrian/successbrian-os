# Sep 4, 2026 Manual General Scout Run

## Overview
Manual execution of General Scout lead generation methods on 2026-09-04 to test batch-level productivity after combined scripts showed low yield.

## Podcast RSS Method
- **Script:** `general_scout_podcast_fresh_sep03.py` (20 fresh terms: urban farming, beekeeping, craft brewing, woodworking, metal detecting, vintage clothing, board game design, home brewing, electric vehicle, sustainable living, miniature painting, calligraphy, pottery making, leatherworking, astronomy for beginners, bird watching, rock hunting, forum discussion, etiquette, letter writing podcasts)
- **Podcasts checked:** 285
- **Feeds with email found:** 65
- **Unique personal emails:** 61
- **Business-name rows rejected:** 2
- **New leads INSERTED:** 0 (all emails already in database → source exhausted for these terms)
- **Verification:** Dedup guard confirmed operational — no duplicates inserted despite finding valid emails.

## Licensing Board Method
Ran individual batches to identify productive sources after combined script showed 0 inserts.

### Batch 4: Montgomery County MD contracts/construction/nonprofit, NJ certified-byzip/outofstate, NOLA DBE, Austin SBE, NY DBE, Chicago Veteran Business
- **Script:** `general_scout_licensing_batch4_0827.py`
- **Unique valid emails fetched:** 13,335
- **New leads INSERTED:** 9
- **Source tag:** general-scout:licensing-board

### Batch 5: CT Contractors, DE Supplier Diversity, DE Small Business, Cambridge Diversity, MD Nutrient Consultants
- **Script:** `general_scout_licensing_batch5_0827.py`
- **Unique valid emails fetched:** 273,029
- **New leads INSERTED:** 0 (exhausted)

### Batch 7: TX HHSC Daycare, VT Childcare, TX PUCT Water/Sewer
- **Script:** `general_scout_licensing_batch7_0827.py`
- **Unique valid emails fetched:** 7,005
- **New leads INSERTED:** 6
- **Source tag:** general-scout:licensing-board

### Batch 8: WA DCYF ECEAP Sites
- **Script:** `general_scout_licensing_batch8_0827.py`
- **Unique valid emails fetched:** 388
- **New leads INSERTED:** 3
- **Source tag:** general-scout:licensing-board

### Batch 9: TX CACFP Centers (7 datasets), TX CACFP Day Care Homes (11 datasets), PA Childcare, Montgomery County MD Childcare Orgs
- **Script:** `general_scout_licensing_batch9_0828.py`
- **Unique valid emails fetched:** 7,766
- **New leads INSERTED:** 3
- **Source tag:** general-scout:licensing-board

### Other Batches
- **Batch 0826 base FIXED** (`general_scout_licensing_str_scrape_0826_fixed.py`): 0 inserts (exhausted)
- **Combined script** (`general_scout_licensing_combined.py`): 0 inserts (exhausted)
- **Vendor batch** (`general_scout_licensing_vendor_0827.py`): 0 inserts
- **DE/IL batch** (`general_scout_licensing_de_il_0827.py`): 0 inserts
- **OR+MD+WA batch** (`general_scout_licensing_or_md_wa_0827.py`): 0 inserts
- **STR Orlando + TX CACFP DCH** (`general_scout_str_orlando_dch_0830.py`): 0 inserts
- **TX Ed/School District Contacts** (`general_scout_tx_ed_lead_gen_0830.py`): 0 inserts

## Summary
- **TOTAL NEW LEADS INSERTED:** 21 (all from licensing-board batches 4, 7, 8, 9)
- **Podcast RSS:** Exhausted for the tested fresh terms — rotate to different niche cluster.
- **Licensing Board:** While combined script and 0826 base FIXED showed exhaustion, individual batches 4, 7, 8, 9 remain productive. Always check batch-level productivity when combined script yields < 10 inserts.

## Verification
- Leads with source='general-scout:licensing-board' in last 20 min: 21
- Leads with source='general-scout:podcast-rss' in last 20 min: 0
- Total in `oliabo_leads` after run: 1,057,028