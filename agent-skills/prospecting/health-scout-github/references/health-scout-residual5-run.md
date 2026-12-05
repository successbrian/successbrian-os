# Health Scout — Aug 2026 Residual #5 Run

**Date:** August 2026 (cron)  
**Status:** Residual combinatorial portfolio angles, ~99.8% niche saturation  
**Outcome:** 12 raw → 5 net-new (6 dupes, 1 title-only skip)

## Harvest Script

Targeted angles: `clinical+data+science+portfolio`, `epidemiology+public+health+data`, `biostatistics+clinical+trial+analysis`, `health+coach+diabetes+app`, `diabetes+logbook+app`, `insulin+calculator+dose+app`, `diabetes+nutrition+tracker+app`, `metabolic+health+data+analysis` with page depths up to p4.

## Results

### Net-New Leads (DB IDs: 235612867–235612871)

| ID | Name | Email | Repo | Topic | Tags |
|----|------|-------|------|-------|------|
| 235612867 | Matthew Kostelny | matthew.kostelny@gmail.com | health-data-science-portfolio (0★) | clinical+data+science+portfolio | health,health-data-science |
| 235612868 | Prakhar Gupta | prakhargupta050829@gmail.com | KEYNOTE-024-Survival-Extrapolation-Dashboard (1★) | biostatistics+clinical+trial+analysis | health,clinical-data-science |
| 235612869 | Sree Ram Bandla | bandlasriram83@gmail.com | Global-Health-Data-Analysis (0★) | metabolic+health+data+analysis | health,health-data-science |
| 235612870 | Leonardo Leal-Mercado | leonardolealm.genomica@gmail.com | Public-Health-Mortality-Analysis-R (0★) | metabolic+health+data+analysis | health,health-data-science |
| 235612871 | Umar Jalabu | uyakubu1@sheffield.ac.uk | Health-tracking_Progressive_Web_App (0★) | diabetes+nutrition+tracker+app_p2 | health,diabetes |

### Dupes Filtered

| Name | Email | Already in DB |
|------|-------|---------------|
| Isabel Jimenez | isa.jimenezal10@gmail.com | Yes (clinical data science portfolio) |
| Jan Luca Kout | jan.kout@proton.me | Yes (clinical data science portfolio) |
| Anawin Symoukda | anwhealthdatasci@gmail.com | Yes (epidemiology public health) |
| Maya Guliyeva | mayaquliyeva034@gmail.com | Yes (insulin calculator app) |
| Luke Beals | lbeals@scopeinfotechinc.com | Yes (health coach diabetes app) |
| Simon Aseno | sbaseno@gmail.com | Yes (epidemiology public health data) |

### Title-Only Skip
- **Dr Nagendra** (nagendraslv619@gmail.com) — "Dr" is a title prefix, passed `is_bad_name()` because 2 chars + second word long enough. GitHub profile has no bio/company/blog. No real first name determinable.

## Key Discoveries

1. **`metabolic+health+data+analysis` is a fresh productive angle** — Untested rephrase of depleted `metabolic+health+tracker`. 2/2 net-new leads. Recommend page 2 depth next run.

2. **`Dr` title prefix pitfall** — Honorifics as standalone first names pass the filter. Need to add `Dr`, `Mr`, `Mrs`, `Ms`, `Prof` to BAD_NAME_PATTERNS or add a pre-check.

3. **Three angles now fully saturated**: `health+coach+diabetes+app`, `insulin+calculator+dose+app`, `diabetes+logbook+app`.

4. **`epidemiology+public+health+data` pages 2-4 fully saturated** — All dupes. Retire this angle.

5. **API usage**: 49/55 calls. Room for 1-2 more page depths per run.

## Recommendations for Next Run

- Push `metabolic+health+data+analysis` to page 2
- Try `public+health+mortality+analysis` as a new combinatorial rephrase
- Try `global+health+data+analysis` targeting Global-Health-Data-Analysis repo-name patterns
- Accept 3-5 leads per run at current saturation level
