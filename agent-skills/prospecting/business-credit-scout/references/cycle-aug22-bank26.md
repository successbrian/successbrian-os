# Cycle — Aug 22, 2026 — Bank #26

**Method:** GitHub repo mining, fresh bank #26 (non-OCA pivot #4). Repos surfaced via
GitHub `search/repositories` API across accounting/ERP/CRM/POS/restaurant/property/
warehouse/logistics/church niches, then deduped against the mined set via
`list_mined_repos.py` (all 22 verified NEW before cloning).

**Bank:** `credit_scout_github_bank26.py` — 22 repos, all cloned successfully (0 CLONE_FAIL).

| Repo | Author lines | Theme |
|------|-------------|-------|
| java110/microcommunity | 9915 | property mgmt |
| crbnos/carbon | 10936 | mfg ERP/MES/QMS |
| aureuserp/aureuserp | 3631 | ERP |
| webvella/webvella-erp | 3566 | ERP/CRM |
| emoss08/trenova | 3582 | TMS |
| invoiceshelf/invoiceshelf | 2817 | invoicing |
| tastyigniter/tastyigniter | 2756 | restaurant |
| vteams/open-source-billing | 2573 | billing |
| idurar/idurar-erp-crm | 1649 | ERP/CRM/acct |
| churchapps/b1admin | 1561 | church mgmt |
| lakasir/lakasir | 1415 | POS |
| ury-erp/ury | 1106 | restaurant |
| evan361425/flutter-pos-system | 1065 | POS |
| meteroid-oss/meteroid | 814 | billing |
| django-crm/django-crm | 706 | CRM |
| pizzaql/pizzaql | 523 | pizza restaurant |
| bailabs/tailpos | 406 | POS |
| fjyktec/modernwms | 147 | warehouse |
| lanij/invoice-dragon | 109 | invoicing |
| fahimanzamdip/triangle-pos | 95 | POS/inventory |
| linxhq/linxbooks | 86 | accounting |
| panshak/accountill | 31 | invoicing |

**Yield:** 447 unique valid emails → 71 founder-grade (grade≥2) → **15 inserted**
(7 grade-3 personal-domain, 8 grade-2 first.last free-mail), 5 skipped (already in DB).

**Cleanup:** 2 junk rejected post-insert (`Ameenahsan Blvk` id=249778503 — 4-char
consonant-only surname; `Arcanedev Maroc` id=249778519 — dev-handle + country name),
1 name-order swap corrected (`Beckmann Timo` → `Timo Beckmann` id=249778528 — German
`lastname.firstname` email-local order).

**Pitfalls discovered / fixes landed in `credit_scout_v3.py` JUNK_WORDS:**
- `blvk` — 4-char consonant-only surname (stylized "black"); the existing
  consonant-only gate only covers 2-3 char surnames, so 4-char clusters still slip.
- `arcanedev` — dev handle used as first name (contains `dev`).
- `maroc` — country name (Morocco FR) used as surname.
- **Name-order swap (not auto-fixable):** `lastname.firstname` email locals (German/
  Dutch convention) reverse first/last. `beckmann.timo@icloud.com` → "Timo Beckmann".
  Leave as manual post-check when the local part's first segment is a common surname.

**Next candidates (verify via list_mined_repos.py before use):**
crater-invoice-inc/crater is the renamed `crater-invoice/crater` (already mined in
bank #3) — SKIP. ever-co/ever-gauzy and haxxorsid/food-ordering-system surfaced as
candidates but were NOT included this cycle; still unmined.
