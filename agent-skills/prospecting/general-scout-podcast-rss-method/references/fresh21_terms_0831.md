# Fresh 21 Terms — 2026-08-31 Run

21 genuinely untried niches (verified zero overlap with 295 prior-run terms).

```
fly tying podcast
homebrew beer podcast
wine making podcast
cider making podcast
honey bee podcast
chainsaw carving podcast
leather working podcast
mini split heat pump podcast
well drilling podcast
septic system podcast
log home podcast
timber frame podcast
backcountry hunting podcast
muzzleloading podcast
long range shooting podcast
black powder podcast
reloader podcast
metal detecting podcast
gem mining podcast
rock tumbling podcast
diesel mechanic podcast
```

## Run Results (2026-08-31)
- Podcasts checked: 161
- Feeds with email: 159
- Unique personal emails: 88
- Business-name rejected: 0
- **New leads INSERTED: 49**
- Runtime: ~87 seconds
- Script: `general_scout_podcast_fresh21_0831.py` (21 terms, RESULT_LIMIT=10)

## Used-Term Detection
To find genuinely fresh terms, scan all prior scripts:
```python
import re, os
used_terms = set()
for fn in os.listdir('/home/successbrian/scripts'):
    if fn.startswith('general_scout') and fn.endswith('.py'):
        with open(f'/home/successbrian/scripts/{fn}') as f:
            txt = f.read()
        for m in re.findall(r'"([^"]+ podcast)"', txt):
            used_terms.add(m)
        for m in re.findall(r"'([^']+ podcast)'", txt):
            used_terms.add(m)
```
Then diff against candidate terms. As of 2026-08-31: 295 terms used, ~450+ viable podcast-niche terms remain untried.
