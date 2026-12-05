# Filtering Improvements — Aug 27, 2026 Session

## Issues Found in Harvest Run

The Aug 27 harvest produced 36 raw leads but significant noise:

### Corporate/Enterprise Emails (should reject)
- `gluck@uber.com` (Adam Gluck - Uber employee)
- `founders@microsoft.com` (Felix Rieseberg - Microsoft employee)
- `mark@wordfence.com` (Mark Maunder - Wordfence founder but corporate domain)
- `heather.cassano@opower.com` (Opower/Oracle employee)
- `jarin@robotmodehq.com` (Jari Nystedt - Robotmode HQ, could be founder)
- `businesssoftware@todorov.me` (Zebra Technologies Corp. - role-based)
- `developerjob@csubs.com` (Ken Redler - role-based)
- `founders@sharelatex.com` (James Allen - Overleaf/ShareLaTeX, acquired)
- `ca@lynxoft.com` (Christophe Meessen - LynxOFT)
- `emueller@emcien.com` / `devjobs@emcien.com` (Eric Mueller - same person, dual emails)

### Role-Based Local Parts (add to BAD_LOCAL)
- `founders@`
- `businesssoftware@`
- `developerjob@`
- `devjobs@`
- `team@`
- `jobs@`
- `careers@`

### Corporate/Business Entity Names (reject in is_bad_name_full)
- "Zebra Technologies Corp."
- "Hugh Hn" (from hugh.hn@gmail.com - 'Hn' is not a surname)
- "Egreen Site1" (from egreen.site1@gmail.com - 'Site1' is not a surname)
- "Shenoy Ameya" (from shenoy.ameya@gmail.com - likely surname.first format, but could be valid)

### GitHub Author Deduplication
Same GitHub author producing multiple leads:
- `nevinera` → Eric Mueller (two emails: emueller@emcien.com, devjobs@emcien.com)
- `johnhess` → John Hess (two emails: john@jthess.com, john@knowledgehound.com)
- `BradRuderman` appeared multiple times

### Email Local-Part Parsing Heuristics
When parsing `first.last@domain`:
- Reject if last part is all caps abbreviation (HN, CEO, CTO, VP, etc.)
- Reject if last part is numeric (Site1, Site2, etc.)
- Reject if last part ≤ 2 chars (Hn, Br, Jr, Sr)
- Reject if first part appears to be company name (business, company, startup)

## Updated Filter Lists

### Additional SKIP_DOMAINS (corporate/enterprise)
```python
SKIP_DOMAINS.update({
    'uber.com', 'microsoft.com', 'opower.com', 'wordfence.com',
    'emcien.com', 'sharelatex.com', 'lynxoft.com', 'valon.com',
    'anysphere.co', 'voxel8.co', 'write.as', 'classlerts.com',
    'idealspot.com', 'webs.com', 'codemix.com', 'paren.com',
    'lucid21.com', 'bayes-shelton.co.uk', 'rachum.com',
    'filipemoreira.com', 'tomparslow.co.uk', 'inodesoft.com',
    'twintechs.com', 'miradorfin.com', 'startuptabs.com',
    'knowledgehound.com', 'robotmodehq.com', 'csubs.com',
})
```

### Additional BAD_LOCAL (role-based prefixes)
```python
BAD_LOCAL.update({
    'founders', 'businesssoftware', 'developerjob', 'devjobs',
    'team', 'jobs', 'careers', 'hr', 'press', 'recruiting',
    'hiring', 'talent', 'people', 'engineering', 'eng',
})
```

### Name Validation Rules (add to is_bad_name_full)
```python
# Reject corporate entity patterns
corporate_patterns = [
    r'\b(corp|inc|llc|ltd|technologies|solutions|systems|group|partners)\.?$',
    r'^[A-Z][a-z]+ [A-Z]{2,}$',  # "Hugh Hn" - short caps surname
    r'^[A-Z][a-z]+ [A-Z][a-z]+\d+$',  # "Egreen Site1" - numeric surname
]

# Reject email-local inferred names with:
# - surname ≤ 2 chars
# - surname all caps (len > 1)
# - surname numeric suffix
# - first name = company keyword
```

## Recommended Pipeline Changes

1. **Pre-filter GitHub authors**: Track seen authors, skip if already produced a lead this cycle
2. **Corporate domain check BEFORE GitHub lookup**: If email domain is known corporate, skip entirely
3. **Role-based email check BEFORE name resolution**: If local part is role-based, skip
4. **Post-harvest dedup by (first,last) within batch**: Same person, multiple emails → keep one
5. **Verify against existing DB**: Check `people.emails` for email existence BEFORE insert (not just ON CONFLICT)

## SQL Insert Pattern Fix (per query-patterns-aug11.md)

The `psql -t -A -c "INSERT ... RETURNING id"` prints both the ID and `INSERT 0 1` command tag.
**Fix**: Use `psql -t -A -q -c` (quiet flag) or parse only first line.

```bash
# Correct pattern
ID=$(psql -t -A -q -c "INSERT ... RETURNING id")
# Or in batch SQL with currval (preferred - single session)
```

## Yield Estimate After Filtering

Expected clean leads after applying above filters: ~8-12 from 36 raw (22-33% yield).
The rest are corporate employees, role-based emails, or bad name parses.