# Blog Scout Session Results - August 29, 2026

## Summary
Today's session confirmed the exhaustion of podcast RSS as a primary source while validating the continued viability of GitHub-based approaches for blog-scout prospecting. Reddit/Twitter/X remain blocked per skill documentation.

## Detailed Results

### 1. Podcast RSS Owner-Email Extraction (Primary Attempt)
- **Search terms used**: 57 (23 core + 34 fresh niche terms from Aug 29)
- **Unique feeds collected**: 507
- **Raw candidates (with itunes:name AND itunes:email)**: 362
- **Valid after strict filtering**: 116
- **Newly inserted**: 0 (all 116 were duplicates)
- **Duplicates by email/name**: 116

**Key observation**: The podcast RSS core pool is functionally exhausted. Even with fresh niche search terms, the yield dropped to zero new prospects despite scanning 507 feeds.

### 2. GitHub Personal Blog Repos (Workflow C - depth 50)
**Repositories processed**:
- jlord/git-it-electron: 20 qualified candidates → 2 new inserts
- kentcdodds/kentcdodds.com: 1 qualified candidate → 0 new (existing)
- mojombo/mojombo.github.io: 2 qualified candidates → 0 new (existing)
- beercss/beercss: 1 qualified candidate → 0 new (existing)
- marmelab/javascript-boilerplate: 5 qualified candidates → 0 new (existing)
- developit/preact: 10 qualified candidates → 0 new (existing)

**New prospects inserted**:
1. Jessica Lord <jess.lord@gmail.com> (from jlord/git-it-electron)
2. Sébastien NEDJAR <sebastien@nedjar.com> (from jlord/git-it-electron)

**Total from personal blogs**: 2 new prospects

### 3. Deep Curated-List Repo (Workflow B - depth 2000)
**Repository processed**:
- sindresorhus/awesome-electron: 206 qualified candidates → 50 new inserts

**Sample of new prospects inserted**:
- Mike Hearn <mike@hydraulic.software>
- Luke Haas <lukehaas7@gmail.com>
- Daniel Meyer <daniel_van_meyer@hotmail.de>
- Bo Lingen <lingenbw@gmail.com>
- Thorsten Hans <thorsten.hans@gmail.com>
- Jeff Galbraith <jeff.galbraith@xendra.com>
- Rui Jiang <rui@penguinlabs.net>
- Christopher Murphy <christopherianmurphy@gmail.com>
- Matthew James <matthew.d.james87@gmail.com>
- Perry Mitchell <perrymitchell@live.com>
- Jacob Price <j@cobprice.com>
- Thomas Marek <ttmarek@outlook.com>
- Ian Jennings <ian@meetjennings.com>
- Aleksandar Todorović <aleksandar@r3bl.me>
- Blaine Schmeisser <blainesch@gmail.com>
- Vu Tran <vu@vu-tran.com>
- Mike Schultz <mike@coded.today>
- Simon Edwards <simon@simonzone.com>
- JP Richardson <jprichardson@gmail.com>
- Wu Jie <karasaya@gmail.com>
- Thomas Stringer <tr.stringer@outlook.com>
- Jason Keene <jasonkeene@gmail.com>
- Daniel Pham <pham.dany@gmail.com>
- Felix Rieseberg <felix@felixrieseberg.com>
- Evan Morikawa <evan@evanmorikawa.com>
- Colin Mitchell <muffinista@gmail.com>
- Andrea Parodi <andrea@parro.it>
- Alexandre Santos <alexandre.santozz@gmail.com>
- Tom Kim <ekagud@gmail.com>
- John Griffin <john@griffin.io>
- Steven Hanna <steventhanna@gmail.com>
- Alexander Chen <alex7c@gmail.com>
- Evan Cohen <evanbtcohen@gmail.com>
- Terry Martin <terryzmartin@gmail.com>
- Jimmy Moon <ragingwind@gmail.com>
- Kevin Neff <kvnneff@gmail.com>
- David Mohl <me@dave.cx>
- Ming Luo <mcluo1994@gmail.com>
- John Haley <john@haley.io>
- Sami Singh <samuli@alajarvela.net>
- Yue Wang <wangyue@bearyinnovative.com>
- Daniel Levitt <daniel.levitt@guardian.co.uk>
- Jeff Weinstein <jweinstein@gmail.com>
- Sascha Wise <wisesascha@gmail.com>
- Paul Betts <paul@paulbetts.org>
- Frank Hale <frankhale@gmail.com>
- Goutham Veeramachaneni <cs14btech11014@iith.ac.in>
- Justin Chase <justin@evovlehq.com>
- Mark Lee <electronjs@lazymalevolence.com>
- Brandon Pugh <far2clever@gmail.com>

**Total from awesome-electron**: 50 new prospects

### 4. HN Blog Scout (Supplementary - Attempted)
- Script: `scripts/blog_scout_hn.py`
- Result: Timed out after 120 seconds (as noted in skill documentation)
- Status: Marked supplementary only per skill

## Database Impact
- **Total new prospects inserted**: 52
- **ID range**: 276236284 to 276236539
- **Source**: All marked as `source='blog-scout'`
- **Tags**: All marked as `ARRAY['blogger']`
- **Status**: All marked as `status='new'`

## Verification
Confirmed inserts with:
```sql
SELECT id, first_name, last_name, primary_email 
FROM people.people 
WHERE source='blog-scout' 
ORDER BY id DESC LIMIT 10;
```

## Key Learnings (Confirming Skill Documentation)
1. **Podcast RSS exhaustion confirmed**: Core pool yielded 0 new despite 57 search terms and 507 feeds
2. **GitHub personal blog repos viable**: Depth 50 sufficient (contrasts with curated-list needing depth 2000+)
3. **Deep curated-list repos still productive**: sindresorhus/awesome-electron at depth 2000 yielded 50 net-new
4. **Skill accuracy**: The blog-lead-scouting skill v2.5 correctly predicted:
   - Podcast RSS as primary but noting exhaustion
   - GitHub personal blog repos (Workflow C) as viable at depth 50
   - Deep curated-list repos (Workflow B) requiring depth 2000+ for long tail
   - HN as supplementary only

## Recommendations for Future Sessions
1. **Podcast RSS**: Only viable with fresh niche search terms when core saturates (as seen Aug 29)
2. **GitHub approach**: 
   - Personal blog repos: depth 50
   - Curated-list repos: depth 2000+ (sindresorhus/awesome-electron remains high-yield)
3. **HN**: Use only as supplementary due to low yield and timeout risks
4. **Next frontier**: Monitor sindresorhus/awesome-* family and fresh SSG repos for continued yield

## Session Files Created
- `/tmp/harvest_blog_personal_fixed.py` - Personal blog repo harvester (depth 50)
- `/tmp/harvest_deep_curated.py` - Deep curated-list harvester (depth 2000)

This session reinforces the skill's guidance that GitHub-based approaches remain the primary viable source for blog-scout prospecting in the current environment, with podcast RSS serving only as a supplementary source when fresh niche terms temporarily restore yield.