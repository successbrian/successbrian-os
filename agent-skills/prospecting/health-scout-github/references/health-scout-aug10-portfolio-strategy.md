# Health Scout — Aug 10 Portfolio Strategy Discovery

## Session: Aug 10, 2026 (cron)

### Context

Legacy health-scout GitHub harvest is 99.8% saturated — 400 people, 325 emails, 155+ topic-search angles all depleted. This session pivoted to an entirely different GitHub search strategy.

### Pivot: Health Data Science Portfolios

Instead of searching for repos ABOUT health topics (CGM, diabetes, GLP-1 — all saturated), search for **personal portfolio sites** created by health data scientists, bioinformaticians, and clinical researchers. These are `.github.io` repos that showcase health-related work — completely distinct repos with zero overlap from the legacy harvest.

### Proven Queries

| Query | Repos Checked | Leads | Hit Rate |
|-------|--------------|-------|----------|
| `health+data+science+personal+website` | 5 | 3 | 60% |
| `bioinformatics+personal+website` | 3 | 1 | 33% |
| `nutrition+science+portfolio` | 3 | 1* | 33% |
| `diabetes+data+portfolio` | 3 | 1 | 33% |
| `metabolic+health+portfolio` | 3 | 1 | 33% |
| `health+informatics+portfolio` | 3 | 1* | 33% |
| `public+health+data+science+portfolio` | 3 | 0 | 0% |
| `wearable+health+portfolio+github.io` | 0 | 0 | — |
| `glucose+monitor+website+github.io` | 0 | 0 | — |
| `weight+loss+data+portfolio` | 0 | 0 | — |
| `clinical+data+science+portfolio` | 3 | 1* | 33% |

*Handle-only commits or noreply emails — no usable lead

**Net: 7 leads from ~12 repos, 58% hit rate, 0% dupe rate with legacy harvest.**

### Leads Captured (DB IDs 235228143–235228151)

| ID | Name | Email | Source Repo |
|----|------|-------|------------|
| 235228143 | Shoaib Ahmed | drahmedshoaibheart@gmail.com | dev.to (medicine tag) |
| 235228144 | Naresh Agarwal | nareshagarwal.na@gmail.com | dev.to (medicine tag) |
| 235228145 | Mohammad Maliki Rafli | moh.malikirafli24@gmail.com | mohmalikirafli.github.io |
| 235228146 | Johanna Albers | jalberslev@gmx.de | johannaalbers.github.io |
| 235228147 | Miaoyuan Wen | mw83@illinois.edu | MiaoyuanWen.github.io |
| 235228148 | Charles Obi | emenikecharles2@gmail.com | Joec-Tech.github.io |
| 235228149 | Charles Hoyt | cthoyt@gmail.com | cthoyt.github.io |
| 235228150 | Khadija Rajab Bilale | khadijabilale6@gmail.com | nhanes-diabetes-analysis-r |
| 235228151 | Uzoma Stephen Uzoma | usumg1165@gmail.com | nhanes-data-analysis-portfolio |

### Successful Sources

1. **dev.to API** — thin but still yields. Tags: `medicine`, `health`, `diabetes`, `weightloss`, `fitness`, `microbiome`. 2 qualified leads from 14+ tags scanned.
2. **GitHub portfolio search** — PRIMARY new vein. Search for `*.github.io` repos with health-adjacent descriptions and extract commit emails.
3. **Direct health blog curl** — 0 personal emails from 5 sites (all institutional/corporate).
4. **SearXNG/DDG** — completely non-functional for health queries. Returns only Wikipedia, Cleveland Clinic, Walmart, Beyoncé.

### Untested Portfolio Queries → TESTED Aug 19, 2026

All 8 previously-untested queries were harvested. Results:

| Query | Repos | Raw Leads | Net New | Key Findings |
|-------|-------|-----------|---------|--------------|
| `clinical+data+science+portfolio` | 6 | 2 | 2 | Md Tariqul Islam (scired.com), Ryan Packer (Yahoo) |
| `public+health+analytics+portfolio` | 6 | 1 | 1 | ASHUTOSH JAYANT — India budget analysis |
| `epidemiology+data+portfolio` | 6 | 3 | 3 | 🔥 Best vein: Godwin Akpan, Antonio M. Hegar PhD, Md Abdullah AL Sadik — all AMR/epidemiology |
| `healthcare+analytics+github.io` | 6 | 0 | 0 | ⛔ DEPLETED — all repos filtered as non-health |
| `biostatistics+portfolio` | 6 | 2 | 1 | Gabriel Demetrios Lafis NEW; Mohammad Maliki Rafli DUPE (already in DB from Aug 10) |
| `medical+informatics+portfolio` | 6 | 1 | 1 | Muhammad Uzair — medication error dashboard (RPh) |
| `food+science+nutrition+portfolio` | 5 | 3 | 1 | Alyan Tariq NEW (Dr. Imran Pasha, Dean of Food Nutrition); Kin Lane DUPE ×2 |
| `wellness+data+portfolio` | 6 | 1 | 0 | ⛔ Qingmin Shi — financial market data, filtered as non-health |

**Aug 19 net:** 9 new leads from 13 raw (69% hit). 3 dupes filtered, 1 non-health. DB IDs: 235229818–235229826.

**Pool status:** All 12 portfolio angles tested. ~70% exhausted. Page 2 depths of `epidemiology+data+portfolio` and `clinical+data+science+portfolio` are the only remaining untapped sources.

### Leads Captured — Aug 19 (DB IDs 235229818–235229826)

| ID | Name | Email | Source Repo |
|----|------|-------|------------|
| 235229818 | Md Tariqul Islam | tariqul@scired.com | Data-Science-Bioinformatics-portfolio |
| 235229819 | Ryan Packer | rtpackr@yahoo.com | clinical-data-science-portfolio |
| 235229820 | ASHUTOSH JAYANT | jayantashutosh@gmail.com | india-union-budget-capability-analysis |
| 235229821 | Godwin Akpan | profjedidiah@gmail.com | Analytics-GIS-GeoAI-Portfolio |
| 235229822 | Antonio M. Hegar PhD | antonio.hegar@protonmail.com | GLASS-AMU-AMR |
| 235229823 | Md Abdullah AL Sadik | sadik.1701151@bau.edu.bd | Epidemiology-of-AMR-portfolio |
| 235229824 | Gabriel Demetrios Lafis | gabriel.lafis@gmail.com | Biostatistics-Research-Platform-R |
| 235229825 | Muhammad Uzair | rphmuhammaduzair@gmail.com | medication-error-dashboard |
| 235229826 | Alyan Tariq | f230719@cfd.nu.edu.pk | Dr.ImranPasha |

### Technique

Same as legacy: `curl` GitHub search API → extract repos matching pattern → `curl` commits API → filter emails → batch SQL. The only change is the search query: `TOPICS = ['health+data+science+portfolio', ...]` instead of `TOPICS = ['cgm+continuous+glucose', ...]`.

### Tag Taxonomy Addition

New tags used this session:
- `health-data-science` — health data science / clinical analytics portfolios
- `bioinformatics` — bioinformatics / computational biology
- `medicine` — medical doctors / clinicians
- `data-science` — general data science with health focus
- `diabetes` — diabetes-specific data work
