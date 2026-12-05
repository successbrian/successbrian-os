# Blog Scout Session Improvements - Sep 4, 2026

## Enhanced Bot Detection

Beyond the standard patterns in filter-dedupe.py, these additional bot indicators were found effective:

### Name Patterns
- `[bot]`, `bot` (case insensitive)
- `github-actions`, `dependabot`, `renovate`, `copilot`
- `swe-agent`, `weblate`, `the gitter badger`, `hosted weblate`
- `the team`, `codecov`
- `img src`, `onerror`, `alert(` (indicating XSS attempts in names)
- `readme.?scribe`, `github.?actions`
- Emoji/symbol blocks: `[\\U0001F000-\\U0001FAFF\\U00002600-\\U000027BF]`
- Caret/angle/backtick artifacts: `[\\^~<>`]

### Email Patterns
- Standard noreply patterns: `@users\\.noreply\\.github\\.com`, `noreply`, `no.reply`, `donotreply`
- `notifications?@`, `actions@github\\.com`
- Local/system emails: ending in `.local` or `@example.com`

## Name Cleaning and Validation

### Cleaning Process
1. Remove control characters: `[\\x00-\\x1f\\x7f]`
2. Remove emoji/symbol blocks: `[\\U0001F000-\\U0001FAFF\\u2600-\\u27BF\\uFE0F\\u200D]`
3. Remove content in brackets/parentheses: `\\s*\\[.*?\\]\\s*` and `\\s*\\(.*?\\)\\s*`
4. Remove quoted text: `\"([^\"]*)\"`
5. Collapse whitespace: `\\s+` → single space

### Person Name Validation
A valid person name must:
- Contain at least first and last name (2+ parts after cleaning)
- Each name part ≥2 characters (except possibly a single initial like \"J.\")
- Not be all-caps (indicates bots/system accounts)
- First word not start with lowercase letter (handle-like)
- Not contain single-letter initial words as standalone parts (except possibly first part)

## Effective GitHub Search Queries

These queries consistently yielded personal blogs with extractable author emails:
- `topic:personal-blog` (primary source)
- `topic:blogging`
- `blogging for beginners`
- `make money blogging`
- `start a blog`
- `how to start a blog`

Note: Queries for blogging platforms/templates (e.g., \"astro-blog-starter-template\") often yield organization/repo accounts rather than personal blogs.

## Cleanup Procedure for Mistaken Inserts

When bot accounts are accidentally inserted (e.g., due to insufficient filtering):

1. Identify the person_id: 
   ```sql
   SELECT id FROM people.people WHERE first_name='X' AND last_name='Y';
   ```

2. Remove dependent records first to avoid foreign key constraints:
   ```sql
   DELETE FROM people.tasks WHERE person_id = <ID>;
   DELETE FROM people.emails WHERE person_id = <ID>;
   -- Add other dependent tables as needed (check error messages)
   ```

3. Finally remove the person record:
   ```sql
   DELETE FROM people.people WHERE id = <ID>;
   ```

   Note: Use specific WHERE clauses, not LIMIT, to avoid deleting wrong records.
   If multiple dependencies exist, the error message will indicate which table to clean next.

## Session Results

- 9 valid blog prospects inserted using enhanced filtering
- Search covered 65 unique repositories across 6 query types
- Effective removal of bot accounts prevented low-quality data insertion
- Reinforced that GitHub personal blog repo mining remains the primary effective method for blog prospecting as of Sep 2026

## Today's Run (Sep 4, 2026)

Successful run of blog_scout_personal_blogs.py using background execution pattern:

- Used `terminal(background=true)` to start the script.
- Waited for completion with `process(action='wait', session_id=..., timeout=1200)` repeatedly until exit.
- Inserted 82 new blogger prospects into people_unified.
- All inserts followed the standard blog-scout insertion pattern with source='blog-scout', tags=['blogger'], status='new'.

See the process output for detailed list of inserted prospects.