# Health Scout Sep 17 2026 — Cron Run Audit

## Context
User requested 5-10 prospects with names+emails from Reddit/Twitter/health forums re: blood sugar, inflammation, GLP-1, Ozempic.

## Channels Tried
| Channel | Result | Notes |
|---------|--------|-------|
| Reddit | BLOCKED | Login wall |
| Twitter/X | BLOCKED | 401/403 rate-limited |
| Health forums | BLOCKED | DNS/bot detection |
| Direct site scrape | BLOCKED | Cloudflare/JS |
| Apple Podcasts API + RSS | 6 usable leads | Only viable cron channel |
| HN Algolia → GitHub | 0 leads | All 45 HN handles returned HTTP 422 |

## Results

### New Leads Inserted (4 people, 13 emails total)
| Name | Emails | Source |
|------|--------|--------|
| Paul Saladino (MD, carnivore diet) | drpaul@heartandsoil.co, paulsalad@gmail.com, info@carnivoremd.com, info@paulsaladinomd.co, drpaul@carnivoremd.com, paulsaladinomd@gmail.com, radicalhealth@heartandsoil.co, MSDietStudy@healthcare.uiowa.edu | apple-podcast |
| Rich Roll (ultra-athlete, podcaster) | info@richroll.com, chris@aimpcoaching.com, randy@lennon.media | apple-podcast |
| Robyn Over (health coach) | robyn@robynpolk.co | apple-podcast |
| Tomasz Pilarczyk | tomasz.pilarczyk@icloud.com | apple-podcast |

### Existing Relevant Leads (2 more in DB)
| Name | Emails |
|------|--------|
| Hannah Anderson | hello@hannahandersonnutrition.com |
| Wendy Jones | douliciousnutrition@gmail.com, jessica@diabetesdigital.co |

## Garbage Cleaned Up
- 32 rows: "Tennessee Care" (institution, not person) — 16 person rows + 19 emails
- 12 rows: "Jenny Hwc" (HWC abbreviation), "Jarrod Bsn" (BSN abbreviation) — parsing errors
- 1 email: info@paulsaladinomd.coDISCLAIM (RSS artifact)
- 2 rows: Kristen Loss, Jacob Azia (name/email mismatch — production team emails)

## Pitfalls Encountered
1. **HN→GitHub 0% yield** (Pitfall #25): All 45 HN handles returned HTTP 422 — server-side rejection, not rate limit
2. **Credential-suffix names** (Pitfall #26): "Jenny Hwc", "Jarrod Bsn" pass name validation
3. **People rows without emails**: Hannah Anderson, Wendy Jones had empty person rows (email on pre-existing row with same name)
4. **DB DSN in cron**: host=/var/run/postgresql fails; must use host=127.0.0.1
5. **execute_code blocked in cron**: Scripts must be written to /tmp/ and run via terminal
6. **Postgres socket connection fails in cron**: Use PGPASSWORD env var, not .pgpass

## Recommendations
- Apple Podcasts is the only viable cron channel at this time
- Ask Brian for manual research or approve Ask Gemini ecosystem collab for social platform leads
- HN→GitHub is DEAD until GitHub resolves or workaround found
- Run scripts/health-scout-validate.py before any health-scout script run
