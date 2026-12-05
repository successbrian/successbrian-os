# Podcast Title Leak Analysis — 2026-08-31

## Problem
Podcast titles containing `Podcast`, `Network`, `Radio`, `Frequency` are slipping through the business-name guard even though those keywords are in `BUSINESS_NAME_RE`.

## Root Cause
`\bPODCAST\b` requires a word boundary immediately after `Podcast`. When a title is `"Trail Mix Running Podcast"`, the word boundary exists before `Podcast` but the preceding character is a space (which is a word boundary), so the issue must be elsewhere.

Actually: `\bPODCAST\b` DOES match `"Trail Mix Running Podcast"` because there IS a word boundary after `t` in `Podcast` (between `t` and the end of the string, or before the final `t`... wait, no).

Let me re-analyze. `"Trail Mix Running Podcast"`:
- `\b` before `P` in `Podcast`: preceding char is space = word boundary ✓
- `\b` after `t` in `Podcast`: following char is `\b` = end of string = word boundary ✓

So `\bPODCAST\b` SHOULD match. But the leak happened. Let me check: the actual inserted names were `"Trail Mix Running Podcast"`, `"Stargazer Podcast"`, etc.

Wait — let me re-read the BUSINESS_NAME_RE from the script:

```python
r'\b(?:...PODCAST|NETWORK|MEDIA|RADIO|CHANNEL)\b|&'
```

With `re.IGNORECASE`. In the original regex without `CAST`, the word `PODCAST` IS there. So `"Trail Mix Running Podcast"` should match `\bPODCAST\b` because:
- `\b` before `P`: space before `P` = word boundary ✓
- `\b` after `t`: end of string after `t` = word boundary ✓

So why did it slip through? The original script didn't have `PODCAST` in the regex... but the SKILL.md says it does. Let me check what was actually in the running script's BUSINESS_NAME_RE:

The script's actual BUSINESS_NAME_RE:
```python
r'\b(?:INCORPORATED|INC|CORPORATION|CORP|LLC|LTD|LLP|COMPANY|CO|P\.?C\.?|PLLC|'
r'PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|'
r'CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES|'
r'CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|'
r'SEMINARY|STOREFRONTS?)\b|&',
```

Note: `PODCAST` is **NOT** in this regex! The SKILL.md documented it as being there, but the actual running script didn't have it. That's the root cause of the leak.

The SKILL.md was ahead of the script — it listed `PODCAST|NETWORK|MEDIA|RADIO|CHANNEL` but the actual running script's regex was missing those keywords. The guard in the running script was out of sync with what was documented in the skill.

## Action Required
When updating the skill with new guard keywords, immediately update the running script at:
```
/home/successbrian/.hermes/profiles/altair/scripts/general_scout_podcast_scrape_0821.py
```

And synchronize the DB trigger `lead_scraper.guard_oliabo_leads_insert()` with the same pattern.

## Confirmed Leaks (2026-08-31)
These passed through the script's guard (missing `PODCAST|NETWORK|RADIO|CAST|FREQUENCY`):
- `Trail Mix Running Podcast` → `trailmixrunningpodcast@gmail.com`
- `Stargazer Podcast` → `williamyanez127@gmail.com`
- `The Trail Network Podcast` → `thetrailnetworkpod@gmail.com`
- `RVFTA Podcast Network` → `livelylittlecampers@gmail.com`
- `Foo Podcasts` → `foo.podcasts@gmail.com`
- `The Worst Illustrator` → `waishianking@hotmail.com`
- `The Evil Dungeon Master` → `vincentwflorio@gmail.com`
- `Norville Rogers Podcast Network` → `jrforasteros@gmail.com`
- `Stargazer Radio` → `sapphiresstarlight@outlook.com`
- `Radio Stargazer - Astronomie...` → `nicolas.artley@me.com`
- `Studio Stargazer` → `cgswoboda@gmail.com`
- `Joshua Cabral, French and Spanish Language Teacher, Coach and Program Consultant`
- `Japanese Teachers of Australia interviews` → `shingo.gs@gmail.com`
- `Korean teacher 한국어 한 조각` → `kiyeon2@gmail.com`
- `Shinegi Duong Vietnamese teacher` → `shinegivietnam@gmail.com`
- `Art of Teacher - هنر معلم` → `fanaeiartclass@gmail.com`
- `Sasquatch_and_Sourdough` → `sasquatchandsourdough@gmail.com`

## Recommended Guard Update
Add to BUSINESS_NAME_RE:
```python
r'\b(?:...|SEMINARY|STOREFRONTS?)\b|&|\bPODCAST\b|\bNETWORK\b|\bCAST\b|\bRADIO\b|\bFREQUENCY\b|\bMEDIA\b',
```

And update DB trigger identically.
