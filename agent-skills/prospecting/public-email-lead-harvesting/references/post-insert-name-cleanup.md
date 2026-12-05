# Post-insert name cleanup — marking brand/org rows 'bad' (0825b)

After a podcast scrape, ~15-30% of inserted rows carry a brand/org `full_name` — the
`artistName` fallback firing when a feed has no `itunes:owner` name. Those are NOT
qualified leads. Mark them `status='bad'` (NEVER DELETE — Brian's "don't delete
knowledge" rule) instead of leaving them polluting the `'new'` pool.

## Word-bounded NON_PERSON regex (copy-paste matcher)

```python
NON_PERSON = re.compile(
    r'\b(llc|inc|corp|ltd|co|company|group|partners?|partnership|holdings?|enterprises?|'
    r'ventures?|capital|associates?|solutions?|services?|systems?|industries|management|'
    r'properties|realty|investments?|construction|builders?|insurance|consulting|'
    r'agency|agencies|technolog|software|digital|marketing|financial|podcast|show|'
    r'network|media|studios?|radio|talk|news|daily|weekly|channel|films?|productions?|'
    r'records?|entertainment|press|magazine|journal|rescue|shelter|sanctuary|society|'
    r'association|foundation|church|ministry|temple|mosque|synagogue|universit|college|'
    r'school|academy|institute|clinic|center|centre|therapy|hospital|healthcare|wellness|'
    r'escape|room|sauce|spice|surf|splendor|nation|sport|summit|divas?|maniac|headspace|'
    r'telehealth|medicare|medicaid|caregiver|compliance|arbitration|mediation|witness|'
    r'report|expert|playbook|acumen|mastering|superinsight|equals|talent|chilling|'
    r'archery|axe|ebike|bicycle|skate|climbing|gym|bail|bonds|server|reporter|security|'
    r'alarm|billing|coding|transcription|casting|modeling|photography|admissions|tutor|'
    r'grant|resume|actuary|benefits|homestead|permaculture|jerky|animal|dog|cat|kennel|'
    r'cattery|nation|onthult|hague|den|summit|adventures|collective|hotline|universe|'
    r'world|club|works|factory|store)\b', re.I)
```

Run it against ONLY today's `'new'` rows
(`source='general-scout:podcast-rss' AND status='new' AND created_at::date = CURRENT_DATE`),
then issue one batched `UPDATE ... SET status='bad' WHERE id IN (...)`.

## False-positive pitfalls (verified 0825b)

- **`Brand` is a real surname** (Hartmut Brand — flagged as "brand"). Do NOT put
  `brand`/`brands` in the NON_PERSON list; `\bbrand\b` kills every person named Brand.
- **`tutor` is a role-prefix, not a name-filter word.** "Tutor Martin" / "Tutor
  Larissa" (tutor podcasts whose artistName is literally `Tutor <firstname>`). The
  full_name is polluted either way — flagging is defensible — but recognise it as a
  role-prefix artifact, not a business entity.
- **`shop` is safe word-bounded** against the surname "Bishop" (matches only the
  standalone word, not the substring). Same `\b`-anchor reasoning as BRAND_WORD_RE —
  never drop the anchors.
- **Always eyeball the flagged list and revert false positives by id**
  (`UPDATE ... SET status='new' WHERE id=...`). Don't trust the regex blindly — a
  36% brand rate in one sample had 1 false positive in 18 flags.

## Reusable script
`~/.hermes/profiles/altair/scripts/general_scout_podcast_cleanup_0825b.py` — reads
today's 'new' podcast-rss rows, flags NON_PERSON matches, prints them, and issues one
batched `status='bad'` UPDATE. Copy-dated per run like the scraper.
