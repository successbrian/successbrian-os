# Session 2026-09-05: Combined Multi-Source Blog Scout

## Task
Find blog prospects (starting blog, growing readership, monetizing) from Reddit, WordPress.org, GitHub.

## Results
- **GitHub**: 1 new prospect (Dave Winer from scripting/Scripting-News)
- **Reddit**: 0 — API blocked (403 "blocked by network security")
- **WordPress.org**: 0 — search URLs returning 404

## Key Learnings

### Reddit API Blocked
- Reddit search API returns HTML "blocked by network security" page instead of JSON
- 403 response with full page HTML, not rate-limit JSON
- Workaround needed: Use Pushshift/redditsearch.io alternative, or skip Reddit for cron runs
- Browser-based scraping would also be blocked

### WordPress.org Search URLs Wrong
- Used: `https://wordpress.org/support/search.php?q=...&search-forum=writing`
- Returns 404
- Correct approach: Use WordPress.org REST API or different search endpoint
- Or skip WP.org for cron — forum scraping is fragile

### GitHub Working but Filtering Too Strict
- Repo `usmanrasheeddev/Blogify-Personal-Blogging-System` had author "usmanrasheed" with email "usmanrasheed.dev@gmail.com"
- Name "usmanrasheed" is single-word → filtered out by `len(parts) < 2`
- Fix: Parse names from email local-part when git author name is single-word/username
  - `usmanrasheed.dev` → "Usman Rasheed" (split on dots, capitalize)
  - `first.last@domain` → "First Last"

### Cron-Safe Pattern Confirmed
- `write_file` + `terminal(background=true)` + `process(action='wait')` works
- `execute_code` blocks subprocess in cron (hard security boundary)
- Script ran successfully in background, completed in ~180s

### Email Validation Heuristic
- Skip emails where local-part contains no dots (e.g., 'user@gmail.com') — often placeholders
- This worked but caught false positive for `usmanrasheed.dev@gmail.com` (has dot but username-based)

## Recommended Changes to Blog-Lead-Scouting Skill

1. **Add name-from-email parser** for single-word git author names
2. **Mark Reddit API as blocked** — use alternative or remove from cron
3. **Fix WordPress.org URLs** or remove from cron
4. **Add more GitHub topic queries**: `topic:digital-garden`, `topic:notes`, `topic:zine`, `topic:personal-website`
5. **Rotate query sets per cron run** to avoid re-harvesting same repos

## Next Steps
- Patch blog-lead-scouting skill with name-from-email extraction
- Create improved cron template with rotating query sets
- Test with broader GitHub topic search