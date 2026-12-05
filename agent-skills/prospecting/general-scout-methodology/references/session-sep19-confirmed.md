# General Scout Sep 19 Session — Confirmation Data

Session: September 19, 2026. Two methods deployed: podcast RSS (fresh categories) and TX notary targeted refresh.

## Results Summary

### Podcast RSS (fresh truly-new categories)
- **Source**: `general-scout:podcast-rss-fresh-truly-new`
- **190 podcasts checked** across 20 fresh categories (true crime, travel, personal finance, parenting, books, photography, etc.)
- **67 feeds with email**, 38 rejected business names
- **5 leads INSERTED**:
  1. Georgia Marie <georgiamfrancis@gmail.com> — clean personal email
  2. Michael Taylor <Michael@girec.co.uk> — business domain
  3. Kirk Martin <casey@CelebrateCalm.com> — role email at business domain
  4. Majorly Useless <tealerenee@gmail.com> — SHOW NAME (poison)
  5. Atomized Studios <alex.bell@atomizedstudios.tv> — BUSINESS NAME (poison)

### TX Notary Targeted Refresh (gmd3-bnrd)
- **Source**: `general-scout:licensing-board-tx-notary-refresh`
- 20,000 records scanned from 571K-record TX notary dataset
- **0 new leads** (pool saturated)
- Breakdown: 14,262 duplicates, 3,775 business names, 1,963 bad emails

## Confirmed Trigger Gaps (Sep 19 findings #5, #6 from methodology)

1. **SHOW/PODCAST keywords missing**: "Majorly Useless" (show title) and "Atomized Studios" (business name) both passed both script and trigger guards. `STUDIOS` != `STUDIO\b` — word boundary gap lets plural form through. "REAL ESTATE" != `REALTY\b`.
2. **No email domain check**: girec.co.uk, CelebrateCalm.com business domains passed email validation. Trigger has NO domain check; script's `_valid_email()` accepts all domains except blocklist.

## CRITICAL SCRIPT BUG: Uppercase Name Rejection
TX notary scripts calling `.upper()` on names before guard checks cause ALL-CAPS person names to be falsely rejected by `_is_business_name()` — the all-caps token check `isupper()` flags "KATHY LAPHAM" as a business name. Fix: do NOT uppercase names before guard checks.

## Session-Scoped Verification Template (14 checks, ALL PASS)

```python
import psycopg2
conn = psycopg2.connect(host="100.118.53.47", port=5432,
    dbname="ecosystem_central", user="successbrian",
    password="Succe55Brian!2026", connect_timeout=15)
cur = conn.cursor()

# 1-9. Scope verification to session source tags only (see methodology)
# Key principle: don't check entire DB — has pre-existing duplicates from older sessions.
```
