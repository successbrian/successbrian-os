# Health Scout — Aug 7 Run (Cron Session)

## Summary: 10 new leads from GitHub API | HealthProfs.com migrated (unavailable)

### Run Context
- **Date:** Aug 7, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 4 category queries × 2 pages = 75 repos → 50 unique → 10 new DB inserts
- **HealthProfs.com:** URL structure migrated; all known city URLs return 404. Source unavailable.

### Leads Inserted

| # | Name | Email | Category | Topic |
|---|------|-------|----------|-------|
| 1 | Jahnavi Tippanaboyana | jxt554@student.bham.ac.uk | Inflammation | IBD proteomic subtyping (Birmingham) |
| 2 | Emmanuel Okeowo | okeowoemmanuelm@gmail.com | Inflammation | Inflammatory speech flagger NLP |
| 3 | Denali Archer | daa46@cam.ac.uk | Inflammation | KZFP inflammation atlas (Cambridge) |
| 4 | Wahyu Wardhana | wahyukusumaw29@gmail.com | Metabolic/Diabetes | Diabetes DNA classification |
| 5 | Jim Parrera | jim.parrera@gmail.com | Metabolic | Country Health Score Power BI |
| 6 | Battu Adhiraj | battuadhiraj@gmail.com | Metabolic | MIS Metabolic Integrity Score |
| 7 | Jiří Novák | novis1928@gmail.com | Weight Loss | Weight loss without starving |
| 8 | Chris Davidson | Christopher.Davidson@gmail.com | GLP-1 | Epistract knowledge graph |
| 9 | Yuval Manor | yuvalmanor@gmail.com | CGM/Blood Sugar | CGM deal calculator |
| 10 | Martinus Purwono | 90185466@bri.co.id | Weight Loss | Weight loss challenge analysis |

### Category Breakdown
- Inflammation/Autoimmune: 3
- Metabolic/Diabetes/Weight: 5
- GLP-1: 1
- CGM/Blood Sugar: 1

### GitHub Saturation Update

**Page 1 (4 queries):** 50 unique repos → 13 email leads → 10 new (3 already in DB)
- Inflammation: 2,856 repos — **SATURATED** (all 3 email leads already in DB)
- Metabolic: 13,001 repos — **FRESH** (5 new leads)
- CGM: 9,005 repos — still yielding new leads
- GLP-1: 54 repos — **SATURATED** (3 email leads, 2 already in DB)

**Page 2 (CGM + Metabolic only):** 25 repos → 6 email leads → 2 new (4 already in DB)
- CGM page 2: 2 leads (1 new — Yuval Manor)
- Metabolic page 2: 4 leads (1 new — Martinus Purwono)

**Key insight:** When page 1 of a category saturates, page 2 of the BROADER categories (metabolic ~13K, CGM ~9K) still yields fresh leads. The narrow categories (GLP-1 ~54, inflammation ~2.8K) saturate fully by page 1.

### HealthProfs.com Migration (Aug 7)

All previously-working city URLs return 404:
- Minneapolis (verified working Aug 6) → 404
- San Diego → 404
- Houston → 404
- Boston → 404

The SPA homepage now lives at `https://www.healthprofs.com/us/members` and routes through JS navigation. ZIP code search partially works but defaults to Acupuncturists category; switching to Nutritionists category via the dropdown is unreliable. Source is unavailable until new URL patterns are discovered.

### Duplicates Filtered
- Dorsa Abrishami, Kunj Patel, Freya Shepherd, Patrick Szalewicz — from Aug 5-6 runs
- Chad Larson, Joseph Carfagno, Pushpraj Gadhvi — from prior scout runs
- Mikolaj Olszewski — false positive (bus map repo, CGM keyword match coincidental)

### DB State (post-run)
- Total health-scout leads: 211
- Total health-scout emails: 131
