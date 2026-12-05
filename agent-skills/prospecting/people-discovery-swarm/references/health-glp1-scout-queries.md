# Health / GLP-1 Scout — GitHub Search Queries

Proven search queries for finding health/GLP-1/blood-sugar leads via GitHub API. Part of the people-discovery-swarm fallback pipeline.

## Multi-Query Strategy

Run all 4 searches in parallel. Each hits a different sub-domain. Union the repos, deduplicate, then fetch commits.

### Query 1: Inflammation / Autoimmune
```bash
curl -s --max-time 15 \
  "https://api.github.com/search/repositories?q=%22inflammation%22+OR+%22anti-inflammatory%22+OR+%22chronic+inflammation%22+OR+%22autoimmune%22+OR+%22inflammatory%22&sort=updated&per_page=15" \
  -o /tmp/gh_health_inflammation.json
```
**Volume:** ~2,848 repos. High relevance: academic research repos, clinical tools.

### Query 2: Metabolic / Weight Loss / Diabetes
```bash
curl -s --max-time 15 \
  "https://api.github.com/search/repositories?q=%22weight+loss%22+OR+%22obesity%22+OR+%22metabolic+health%22+OR+%22insulin+resistance%22+OR+%22type+2+diabetes%22&sort=updated&per_page=15" \
  -o /tmp/gh_health_metabolic.json
```
**Volume:** ~12,983 repos. Broadest category — filter for personal repos (not orgs, not AI-generated).

### Query 3: Blood Sugar / CGM / Insulin
```bash
curl -s --max-time 15 \
  "https://api.github.com/search/repositories?q=%22blood+sugar%22+OR+%22glucose+monitoring%22+OR+%22cgm%22+OR+%22insulin+pump%22&sort=updated&per_page=10" \
  -o /tmp/gh_health_cgm.json
```
**Volume:** ~8,960 repos. High signal: CGM/insulin devs are personally motivated (often diabetic themselves or building for family).

### Query 4: GLP-1 / Ozempic / Semaglutide (HIGH PRECISION)
```bash
curl -s --max-time 15 \
  "https://api.github.com/search/repositories?q=ozempic+semaglutide+wegovy+mounjaro+tirzepatide+in:description,readme&sort=updated&per_page=10" \
  -o /tmp/gh_health_glp1.json
```
**Volume:** ~52 repos. **Highest signal-to-noise ratio** — 7/8 repos with commits had real emails. Use `in:description,readme` to avoid noise repos that just happen to mention the drug name in code.

## Proven Yield

### Raw email discovery (Aug 5, 2026)

| Category | Repos searched | Leads found | With email | Raw hit rate |
|----------|---------------|-------------|------------|-------------|
| Inflammation | 15 | 2 | 2 | 13% |
| Metabolic/Weight | 15 | 11 | 9 | 60% |
| Blood Sugar/CGM | 10 | 7 | 7 | 70% |
| GLP-1/Drugs | 8 | 8 | 6 | 75% |
| **Total** | **~37** | **26** | **24** | **65%** |

### Insertable leads — first+last name filter (Aug 6, 2026 re-run)

| Metric | Count |
|--------|-------|
| People with real (non-noreply) emails | 35 |
| Already existed in DB | 9 |
| New to DB (not yet inserted) | 26 |
| **Passed first+last name validation (≥2 chars each)** | **3** |
| **Real insert rate** | **~8%** |

**The 65% figure is raw email discovery, NOT insertable leads.** GitHub commit authors overwhelmingly use single-token usernames (`stizox45`, `guojj1122`, `carter-bakerce2669`) — these have real emails but no first+last name. The health niche is especially bad for this because most health-related repos are academic/solo projects where the author's GitHub handle IS their identity. Only ~1 in 12 discovered emails maps to a usable full name.

**Aug 6, 2026 (second run):** 10 health repos queried, 4 parseable names found, 3 already in DB from Aug 5 run, 1 new (Namita Sharma — anti-inflammatory meal planner). 8% insert rate holds steady. All 4 GLP-1 repos returned commits; highest-yield repos: `DasIcht/peptytrack` (GLP-1 tracker, protonmail), `fachinformatiker/glp1-tracker`, `DorsaAbrishami/GLP1_Analysis`, `yebgallery/metabolic-care-assistant` (blood sugar AI).

## Pitfalls

### ❌ Mixed bare-word + quoted-phrase OR breaks GitHub parser
```bash
# BROKEN — returns 0 repos
"blood+sugar"+OR+"glucose+monitor"+OR+"diabetes+tracker"+OR+"GLP-1"+OR+"ozempic"+OR+"semaglutide"
```
**Fix:** Split into separate searches. Keep quoted phrases together; put bare drug names in their own search with `in:description,readme`.

### ❌ Drug-name-only search without `in:` filter returns noise
```bash
# Returns repos with GLP-1 in package names, config files, etc. — not health-focused
ozempic+semaglutide+tirzepatide
```
**Fix:** Add `in:description,readme` to scope the search to repos that are ABOUT the drug.

### GitHub noreply emails — the person is real, the email is useless
Some devs enable email privacy. Their repos show up but commit emails are `123456+username@users.noreply.github.com`. Insert the person record anyway (tag them as needing email enrichment) — don't skip them. 2 of 26 leads had only noreply.

## DB Insertion Tags

Use these tags for health-scout leads:
```sql
-- General health
ARRAY['health','glp1','metabolic']

-- Blood sugar / CGM specific
ARRAY['health','glp1','metabolic','blood_sugar']

-- Source tag
source = 'health-scout'
```

## Browser-Based Sources

### ✅ HealthProfs.com — PRIMARY SOURCE (browser, direct URL nav)

**This is the highest-quality health lead source.** Real names + phone numbers + credentials in plain HTML. No login required. See `references/healthprofs-scraping-pattern.md` for full pattern.

**Yield:** ~10 insertable leads per city page (~20 listings/page, ~50% pass relevance filter). Chicago: 10 (Aug 6), Minneapolis: 15 (Aug 6), Denver: 9 (Aug 6). 34 total across 3 cities.

**URL pattern:** `https://www.healthprofs.com/us/nutritionists-dietitians/{state}/{city}`

**Key credential tags to prioritize:**
- `CDCES` → Certified Diabetes Care and Education Specialist (GOLD — directly relevant)
- `diabetes`, `blood sugar`, `weight management` in blurbs
- `inflammation`, `chronic pain`, `gut health` in blurbs

### ❌ Blocked (don't waste time)

When SearXNG is down, these sources are also inaccessible:
- **Reddit** (www + old.reddit.com) → JS challenge / login redirect
- **Twitter/X** → login wall (even nitter.net mirror returns empty)
- **DiabetesDaily** → access denied (aggressive bot detection)
- **TuDiabetes** → DNS not resolvable
- **web_extract** with SearXNG backend → fails; needs firecrawl/tavily/exa

### Priority order for health scout

1. **HealthProfs.com** — browser, best yield, real names + phones
2. **GitHub API** — low insertable yield (~8%) but has real emails; use as supplement
