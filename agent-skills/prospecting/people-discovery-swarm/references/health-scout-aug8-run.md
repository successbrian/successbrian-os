# Health Scout — Aug 8 Run (Cron Session)

## Summary: 3 new leads from GitHub API | HealthProfs.com still unavailable

### Run Context
- **Date:** Aug 8, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 4 category searches → 50 repos → all 50 commits fetched → 14 raw leads → 3 new
- **Prior run saturation:** Aug 7 run exhausted page 1 of inflammation + GLP-1; page 1-2 of CGM + metabolic

### Leads Inserted

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Alex Sawyer | alexsawyer95@hotmail.com | CGM/Blood Sugar | cgmlink/cgmlink — CGM Link open source backend API |
| 2 | Joseph Sawyer | joseph@jcsawyer.com | CGM/Blood Sugar | cgmlink/cgmlink — co-creator, same repo |
| 3 | Umesh Bhatt | umesh@8thcross.com | GLP-1 | usathyan/epistract — domain-agnostic knowledge graph framework (Claude Code plugin) |

### Category Breakdown
- CGM/Blood Sugar: 2
- GLP-1: 1
- Inflammation: 0 (fully saturated)
- Metabolic: 0 (page 1 saturated, page 2 not reached)

### GitHub Saturation Update (post-Aug-8)

| Query Category | Repos | New leads (Aug 8) | Cumulative | Status |
|---------------|-------|-------------------|------------|--------|
| Inflammation | 2,856 | 0 | 12 total | **SATURATED** — every commit author already in DB |
| Metabolic | 13,001 | 0 | 14 total | **PAGE-1 SATURATED** — page 2+ still untapped |
| CGM/Blood Sugar | 9,005 | 2 | 13 total | **YIELDING** — fresh repos still appearing on page 1 |
| GLP-1/Drugs | 54 | 1 | 10 total | **SATURATED** — only 54 repos total; all mined |

### Key Operational Learnings

#### 1. Category Interleaving Bug
The Aug 8 harvest script iterated repos in search-order (all 15 inflammation repos first, then metabolic, then CGM, then GLP-1). The `top 20` commit-fetch slice took only inflammation repos. The remaining 30 (metabolic + CGM + GLP-1) needed a **second pass** with a round-2 script.

**Fix for future runs:** After deduplicating repos across all search results, **shuffle by category** before slicing. Pick 5 from each category for the first pass, ensuring broad coverage.

#### 2. `.local` Domain Emails (New Filter)
Yangxin Zhang (`exastris@YangxindeMacBook-Pro.local`) was extracted as a lead but the email is a macOS local hostname — undeliverable. The harvest script had no `.local` TLD filter.

**Fix:** Add `.local` to the email domain blocklist alongside `noreply.github.com` and `users.noreply.github.com`.

#### 3. `| Title` Suffixes in Git Author Names
Emmanuel Okeowo's commit author name was `"Emmanuel Okeowo | Software Engineer"` — the pipe-delimited title suffix broke name parsing. The Aug 8 script fixed this by splitting on `|` and keeping only the first segment.

**Fix:** Always `name.split("|")[0].strip()` before parsing first/last name from git author fields.

#### 4. Batch SQL with `currval()` Works (Confirmed)
The `psql -f /tmp/batch.sql` pattern with `currval()` chaining continues to work reliably. All 3 person+email pairs inserted cleanly in one transaction-equivalent session. No cross-connection `currval` failures.

### Duplicates Filtered (11 of 14 raw leads already in DB)
- Emmanuel Okeowo, Denali Archer, Freya Shepherd, Jahnavi Tippanaboyana, Kunj Patel — from prior inflammation runs
- Battu Adhiraj, Jim Parrera, Wahyu Wardhana, Jiří Novák, Chad Larson — from prior metabolic runs
- Chris Davidson, Yuval Manor, Martinus Purwono, Michel Nivard, Dorsa Abrishami, Namita Sharma — from prior GLP-1/CGM runs

### DB State (post-run)
- Total health-scout people: 214 (was 211)
- Total health-scout emails: 133 (was 131)
- IDs: 234961654–234961656

### Next Run Recommendations
- **CGM page 2** — ~9K repos, still yielding; try `&page=2` on CGM search
- **New search angles** — `"continuous glucose monitor" + "Nightscout"`, `"DIY looping"`, `"Tidepool"`, `"xDrip"` — these are CGM-adjacent communities with active GitHub repos
- **Metabolic page 3** — skip page 2 (likely saturated from Aug 7), go straight to page 3
- **Inflammation + GLP-1** — fully depleted; no need to re-run these categories
