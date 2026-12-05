# Health Scout — Rotation Saturation & Query Cycling (Aug 7, 2026)

Key operational learnings from the Aug 7, 2026 health scout run.

## City Rotation Saturation Confirmed

After scraping 5 cities (Minneapolis, Chicago, Denver, Austin, Phoenix) on Aug 6, the Aug 7 run hit:

| City | Listings reviewed | New inserts | Status |
|------|-------------------|-------------|--------|
| Atlanta, GA | ~20 | 0 | **Fully saturated** — all 16 leads already in DB |
| Seattle, WA | ~24 | 0 | **Fully saturated** — all 16 leads already in DB |
| Portland, OR | ~24 | 7 | **100% fresh** — first time scraping this city |

**Takeaway:** The city rotation strategy works exactly as designed. Once a city is scraped, subsequent runs return 0 new leads. Always rotate to the NEXT unscraped city in the queue.

**Current rotation state (Aug 7, 2026):**
- ✅ Scraped: Minneapolis, Chicago, Denver, Austin, Phoenix, Atlanta, Seattle, Portland
- ⏳ Next: San Diego, Houston, Boston, Miami, Dallas, New York, Los Angeles

## GitHub Query Category Rotation

The 4-query GitHub strategy can also saturate per-category. Aug 7 findings:

| Query Category | Repos | New leads | Status |
|---------------|-------|-----------|--------|
| Inflammation | 2,855 | 0 | **Saturated** — all 3 email leads already in DB |
| Metabolic/Weight | 12,995 | 3 | **Fresh** — Ker Yee, Martinus Yudi Purwono, Chad Larson |
| Blood Sugar/CGM | 9,001 | 2 | **Fresh** — Veer Pratap Singh, Muhammed Umer |
| GLP-1/Drugs | 54 | 0 | **Saturated** — all leads from prior runs |

**Takeaway:** When one GitHub query category returns all duplicates, the OTHER categories are the source of fresh leads. Always run all 4 queries — the highest-precision category (GLP-1, ~52 repos) saturates fastest because it has the smallest pool. The broader categories (metabolic ~13K repos, CGM ~9K repos) refresh with new commits continuously.

## DB Discovery Pitfall

`psql -l` output can be truncated (shell limits, piped output). The `people_unified` database may not appear in the first 20 lines. Always verify with a targeted search:

```bash
# DON'T rely on: psql -l | head -20
# DO:
psql -h /var/run/postgresql -U successbrian -l -t -A | grep people_unified
# Or search all databases for the target schema:
for db in $(psql -h /var/run/postgresql -U successbrian -l -t -A | cut -d'|' -f1); do
  result=$(psql -h /var/run/postgresql -U successbrian -d "$db" -t -A \
    -c "SELECT 1 FROM information_schema.tables WHERE table_schema='people' AND table_name='people' LIMIT 1;" 2>/dev/null)
  [ -n "$result" ] && echo "FOUND people.people in: $db"
done
```

This ensures the INSERT script targets the correct database before running batch operations.

## Portland Highlights (Aug 7, 2026)

**3 CDCES in one city** — highest CDCES density found across all 8 scraped cities:

- **Ariela Nielson** — MS,RD,CDCES,LD,CD — has T1 diabetes herself, "Nielson Nutrition & Diabetes Care, LLC" — Portland OR 97203 — (971) 298-7784
- **Kaitlin Mueller** — RDN,LD,CD,CDCES — "Wholesome Health", chronic disease reversal, meal planning — Portland OR 97219 — (971) 260-4461
- **Jody Halouska** — RD,LDN,CDCES — wellness advocate, sustainable lifestyle — Portland OR 97215 — (872) 259-7074

Other notable Portland leads:
- **Caitlin Sloane** — MS,RDN,CD,CIEC — Nutrition Studio, T1/T2 diabetes + PCOS + autoimmune + digestive — (503) 213-4510
- **Leo Fischer** — MscN,CN — "results guaranteed or your money back", diabetes/heart disease reversal — (508) 544-0663

## GitHub Highlights (Aug 7, 2026)

All 5 leads came from CGM + metabolic categories (inflammation + GLP-1 were saturated):

| Name | Email | Repo | Topic |
|------|-------|------|-------|
| Veer Pratap Singh | xyresiiic@gmail.com | xyresiiic/CGM-LAB | Glucose monitoring lab |
| Muhammed Umer | muhammedumerk228@gmail.com | yebgallery/metabolic-care-assistant | Blood sugar AI assistant |
| Chad Larson | hippocratesdogood@gmail.com | hippocratesdogood-hub/Metabolic-Tracker | Metabolic tracking |
| Ker Yee | kychong-wm24@student.tarc.edu.my | keryee18/Obesity-levels | Obesity prediction |
| Martinus Yudi Purwono | 90185466@bri.co.id | meiichin/weight-loss-challenge-batch-2 | Weight loss challenge |
