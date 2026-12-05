# Sep 10, 2026: Fresno-Metro Wellness/Fitness Lead Discovery Session

## Summary
Discovered fresh real-person wellness/fitness leads from direct websites in Fresno metro area (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) using cURL and text extraction techniques.

## Sites Processed & Results

### 1. Blue Moon Yoga (Fresno, CA)
- **URL**: https://bluemoonyogastudios.com/meet-the-team/
- **Size**: ~246 KB
- **Extraction Method**: `curl -sL --compressed --max-time 30 URL | grep -oP '<h2[^>]*>.*?</h2>'`
- **Key Finding**: 40+ instructor names found in h2 tags
- **Sample Names**: Britney Easton (owner), Mike Easton, Molly Kaminski, Sara Rodriguez, Chris Ray, Chrissy Gunn
- **Filtering Needed**: Removed non-person heading "Opportunities to Join the Team!"
- **Verification**: Britney Easton confirmed as owner via web search

### 2. Four Corners Yoga (Fresno, CA)
- **URL**: https://fourcornersyoga.com/team/
- **Extraction Method**: Same h2 tag extraction
- **Key Finding**: 20+ instructor names
- **Sample Names**: Aleyna Besmer, Amanda Stetler, Crystal Uyeno, Jennifer Renney

### 3. Rooted Heart Yoga (Fresno, CA)
- **URL**: https://www.rootedheart.yoga/team-1/
- **Extraction Method**: `curl -sL --compressed --max-time 30 URL | grep -oP '<[^>]+>.*?</[^>]+>' | sed -E 's/<[^>]+>//g' | sed '/^[[:space:]]*$/d'`
- **Key Finding**: 8+ instructor names in visible text content
- **Sample Names**: Crystal Uyeno, Nayantara Rodrigues, Dustin Montez, Amanda Stetler

### 4. Anew Dawn Massage & Wellness Therapy (Fresno, CA)
- **URL**: https://anewdawn.massagetherapy.com/about-the-practitioner/
- **Extraction Method**: Text content extraction (same as above)
- **Key Finding**: 1 practitioner name
- **Name**: Dawna Lord (Owner, Reiki Master & Certified Massage Therapist)

### 5. Intently.co Chiropractor Directory (Fresno, CA)
- **URL**: https://www.intently.co/suppliers/United+States/Fresno/Chiropractor
- **Extraction Method Attempted**: Email regex extraction
- **Result**: No emails found with standard patterns (site may have changed or requires different approach)
- **Patterns Tried**:
  - `grep -oP '[A-Z][a-z]+ [A-Z][a-z]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'`
  - `grep -oE '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'`

## Effective Techniques Used

### Heading-Based Extraction (Most Effective)
```bash
curl -sL --compressed --max-time 30 "URL" | grep -oP '<h2[^>]*>.*?</h2>' | \
grep -v "Opportunities to Join" | \
sed -E 's/<[^>]+>//g' | \
sed '/^[[:space:]]*$/d'
```

### Text Content Extraction (For Sites with Names in Paragraphs)
```bash
curl -sL --compressed --max-time 30 "URL" | \
grep -oP '<[^>]+>.*?</[^>]+>' | \
sed -E 's/<[^>]+>//g' | \
sed '/^[[:space:]]*$/d' | \
grep -E '[A-Z][a-z]+ [A-Z][a-z]+'
```

## Observations & Notes

1. **Blue Moon Yoga**: Site uses plain `<h2>` tags for instructor names (not data-bg filenames as previously noted in skill)
2. **Filtering Critical**: Even on known-good sites, must filter non-person headings like:
   - "Opportunities to Join the Team!"
   - "Meet our team"
   - Section headers, navigation text
3. **Text Extraction Valuable**: For sites like Rooted Heart Yoga, names are embedded in descriptive text content rather than clean heading tags
4. **Verification Important**: Always verify novelty before counting as new leads (check against existing database)
5. **Intently.co Variability**: Email extraction results may vary; site structure changes can break standard patterns

## Novelty Rate Context
Consistent with Sep 5, 2026 session findings: Even with known-working sites, novelty rates can be low (<1%) when NPI and other sources are saturated. Always implement novelty checking as part of extraction pipeline.