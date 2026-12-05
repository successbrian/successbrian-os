# Phrase-Based Search + GitHub Name Resolution — Aug 28, 2026 Session

## Key Finding

When the intent-based HN queries (`credit_scout_v3.py`) are saturated (0 inserts from 653 authors), **email-offering phrase search + GitHub name resolution** produces fresh prospects.

## Workflow

1. **Search HN Algolia for email-offering phrases** combined with business context:
   - `"my email is"`, `"reach me at"`, `"email me at"`, `"contact me at"`
   - `"shoot me an email"`, `"drop me an email"`, `"ping me at"`, `"happy to chat"`
   - Business-owner phrases: `'"my business" "email"'`, `'"my startup" "email"'`, etc.

2. **Validate with business context filter** — comment must contain startup/founder/business/credit/funding/loan/entrepreneur/llc/saas/bootstrapped keywords.

3. **Extract emails with FIXED regex** (explicit delimiters only — no bare "at"/"dot" inside words):
   - Standard: `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`
   - Explicit obfuscation: `[at]`/`(at)`/`&#64;` with `[dot]`/`(dot)` — word boundaries required
   - Spaced form: `"name at domain dot com"` — requires whitespace around at/dot

4. **Name resolution priority**:
   a. **HN profile about field** — `name_from_about()` with label-line skipping
   b. **GitHub API** — `GET /users/{hn_username}` → `name` field (rate limit: 60/hr, sleep 7s)
   c. **Email local part** — `name_from_email_local()` with TLD segment rejection

5. **Stricter name validation** — reject common English words as name parts:
   - ENGLISH_WORDS = {'you','can','know','am','is','are','was','were','be','to','too','do','for','and','or','but','if','then','so','as','at','by','of','on','in','off','out','up','down','no','yes','how','why','what','when','where','which','who','whom','whose','this','that','these','those','the','a','an','some','any','all','every','each','both','either','neither','one','two','three','very','just','only','also','even','still','now','here','there','says','said','say','will','would','could','should','may','might','must','shall','going','got','get','has','have','had','want','need','use','used','way','day','time','year','work','last','next','first','second','week','month','new','old','good','bad','big','small','long','short','much','many','more','most','least','less','such','same','different','own','other','another','few','seems','looks','feels','becomes','leaves','me','my','mine','we','us','our','ours','they','them','their','theirs','he','him','his','she','her','hers','it','its','i','im','ive','id','ill','youre','youve','youd','weve','theyre','theyve','isnt','arent','wasnt','werent','hasnt','havent','hadnt','doesnt','didnt','wont','wouldnt','cant','couldnt','shouldnt','dont','didnt','ill','youll','well','oh','ah','hey','hi','yo','ok','okay','hmm','yep','nope','nah','bro','dude','man','guy','gal','kid','pal','bud','folks','team','crew','gang','mate','buddy','friend','ppl','people','human','being','life','live','living','real','true','right','left','back','front','end','start','stop','begin','finish','open','close','read','write','think','thought','make','made','making','let','take','took','taken','gave','given','go','went','gone','come','came','coming','going','see','saw','seen','looking','watched','told','says','asked','answered','help','helping','please','thanks','thank','sorry','excuse','congratulations','congrats','welcome','pardon','hello','bye','goodbye','morning','afternoon','evening','night','today','tomorrow','yesterday','already','yet','still','now','soon','later','earlier','currently','previously','finally','eventually','initially','recently','actually','basically','simply','really','very','quite','rather','enough','sure','okay','fine','ok','correct','incorrect','true','false','fake','actual','virtual','digital','physical','online','offline','remote','local','global','national','international','regional','central','east','west','north','south','mid','amazing','awesome','great','nice','cool','best','worst','better','worse','fast','slow','hard','easy','simple','complex','difficult','possible','impossible','likely','unlikely','probably','maybe','perhaps'}

6. **DB dedup before insert** — check `people.emails` for existing email (indexed query) before any insert.

## Results (Aug 28, 2026)

| ID | Name | Email | Source | Name Source |
|----|------|-------|--------|-------------|
| 275164150 | Aaron Brethorst | aaron@onebusaway.org | "email me at" | email local part |
| 275164151 | Manuel Longo | manuel.longo@bamwor.com | "drop me an email" | email local part |
| 275164206 | Chrystian Schutz | chrystian.schutz@gmail.com | "drop me an email" | email local part |
| 275164208 | Erik Wiffin | erik.wiffin@gmail.com | "bootstrapped email" | email local part |
| 275164267 | Sayan De | sayandeten@gmail.com | "side hustle email" | HN about field |
| 275164268 | Jeremy Sachs | career@rezmason.net | "side hustle email" | GitHub (Rezmason) |
| 275164269 | Henry Lockett | elnino@uisual.com | "side project email" | GitHub (henlo) |
| 275164504 | Kate Houck | kate@vonhouck.com | "my startup email" | HN about + domain |
| 275164548 | Casey McNeil | caseymcneil@gmail.com | "bootstrapped email" | GitHub (gilli) |
| 275164549 | Clint Mathews | mathewsclint28@gmail.com | "side project email" | HN about field |

**Total: 10 new prospects** (7 immediately enriched, 3 new status)

## Bug Fixes Applied

- **Fixed "Clint Chargers" → "Clint Mathews"**: `name_from_about()` incorrectly extracted "Chargers" from "EV charging platform — 8,200 connected chargers" instead of the leading "Clint Mathews." — fixed by cross-referencing GitHub profile.
- **Fixed "You Can" / "Skgupta Know" / "Oie Amo"**: Added ENGLISH_WORDS filter to reject common English function words as name parts.
- **Fixed "Mcneil" → "McNeil"**: Corrected Irish surname capitalization.

## Files

- `/tmp/credit_scout_phrases.py` — Main phrase-based search script (imports from credit_scout_v3)
- `/tmp/credit_scout_supplemental.py` — Supplemental script with GitHub fallback + ENGLISH_WORDS filter

## Next Cron

Run phrase-based search when `credit_scout_v3.py` inserts 0 new prospects. Use the supplemental script with GitHub fallback for maximum yield.