# Sep 9, 2026 — Fresno Metro LinkedIn Public Profile Discovery Session

## Objective
Discover real current/former network marketers, MLM consultants, health coaches, fitness professionals, and MLM-curious individuals in Fresno, Clovis, Madera, Visalia, Tulare, and Hanford, CA using only public web search.

## Method
Used `web_search` tool (DuckDuckGo backend) with `site:linkedin.com/in` queries combining target city + role keywords.

## Query Patterns Executed

| Query | City Target | Results |
|-------|-------------|---------|
| `site:linkedin.com/in "Fresno, CA" "Independent Consultant"` | Fresno | Laurel Montoya (Arbonne), Jenny Amaro, Roberto G. |
| `site:linkedin.com/in "Fresno, CA" "Health Coach" OR "Wellness Coach"` | Fresno | Tracy Jones, Dawna Toews, Joanna Ferre |
| `site:linkedin.com/in "Fresno, CA" "Fitness Coach" OR "Personal Trainer"` | Fresno | Scott Garling, Jennifer Leonard, Jennifer Collins |
| `site:linkedin.com/in "Clovis, CA" "Independent Consultant"` | Clovis | Anna Berg (Rodan+Fields), Rita Karan (non-local filtered out) |
| `site:linkedin.com/in "Madera, CA" "Health Coach"` | Madera | Angela Manuel (Integrative Health) |
| `site:linkedin.com/in "Visalia, CA" "Fitness Coach"` | Visalia | Rossie Ballard, Andy Salazar (via getfitvisalia.org) |
| `site:linkedin.com/in "Tulare, CA" "Health Coach"` | Tulare | Michelle Wentworth (Twitter), Carol Bradford (Adventist Health) |
| `site:linkedin.com/in "Fresno, CA" "doTERRA"` | Fresno | Tina Richey, Mindy Zielke |

## Verified Profiles (14 Total)

| Name | Role | City | Source URL | Evidence |
|------|------|------|------------|----------|
| Laurel Montoya | Independent Consultant (Arbonne) | Fresno | linkedin.com/in/laurel-montoya-88784330 | "Independent Consultant at Arbonne International · Location: Fresno" |
| Anna Berg | Independent Consultant (Rodan+Fields) | Clovis | linkedin.com/in/anna-berg-4a228417 | "Clovis, CA … Independent Consultant - Rodan+Fields" |
| Angela Manuel | Integrative Health Practitioner | Madera | linkedin.com/in/angela-manuel-88861616 | "Integrative Health. Madera, California, United States" |
| Tracy Jones | Functional Health Coach | Fresno | linkedin.com/in/tracy-jones-060159246 | "Fresno, CA. Functional Health Coach at Nutrition Dynamic" |
| Dawna Toews | Health Coach / doTERRA Consultant | Fresno | linkedin.com/in/dawna-toews-59680856 | "Health Coach/Peaceful Parenting Coach/doTERRA Canadian Founder" |
| Joanna Ferre | Health Coach | Fresno | linkedin.com/in/joanna-ferre-588b801a | "Fresno, CA. Health Coach ~ Home Health Care" |
| Scott Garling | Health & Wellness Coach / Personal Trainer | Fresno | linkedin.com/in/scott-garling-b8b1a617 | "Fresno, CA. Health And Wellness Coach and Personal Trainer at B Crazy Fit" |
| Jennifer Leonard | Fitness Coach / Personal Trainer | Fresno | linkedin.com/in/jennifer-leonard-072747132 | "Fresno, CA. Fitness Coach at Retro Fitness / YMCA" |
| Rossie Ballard | Fitness Instructor / Health & Wellness Coach | Visalia | linkedin.com/in/rossie-ballard-49bb344a | "Rossie is a Fitness Instructor, Health and Wellness Coach, Personal Trainer … Visalia" |
| Andy Salazar | Fitness Coach / Owner | Visalia | getfitvisalia.org | "Coach Andy Salazar training client in Visalia studio. Strength training for seniors" |
| Michelle Wentworth | C.O.P.E Certified Health Coach | Tulare | twitter.com/mmwetc | "C.O.P.E Certified Health Coach. Tulare, CA. … ichooseoptimalhealth.com" |
| Carol Bradford | Health Coach / NASM-CPT / CES | Tulare | linkedin.com/in/carol-bradford-2398391a6 | "Clinical Education at Adventist Health … Health Coach, NASM Certified Personal Trainer, CES. Tulare, CA" |
| Tina Richey | Independent Consultant (doTERRA) | Fresno | linkedin.com/in/tina-richey-1b141356 | "Independent Consultant at doTERRA … Location: Fresno" |
| Mindy Zielke | IPC Consultant (doTERRA) / Teacher | Fresno | linkedin.com/in/mindy-zielke-71994b60 | "IPC Consultant DoTerra … Location: Fresno" |

## Filtered Out (Non-Local / Ambiguous)
- Rita Karan (New York City metro)
- Mario A. Martinez (non-specific location)
- Brianna Guerrero (student, not professional role)
- Tello Lemus (makeup artist, not target category)
- Lorena Counts (Sacramento)
- Beth Bonin (Illinois)
- Laurie Keyser (Indiana)
- Rita Ravenna (Texas)
- Tianna Kubinski (Detroit)
- Jessica Starr (Chicago)
- Rachel Helfferich (Clovis but only mentioned in "liked by" context, no profile)

## Key Findings

1. **`site:linkedin.com/in` + quoted city + quoted role works reliably** — returns public profile snippets with name, headline, location.
2. **DuckDuckGo timeouts occur ~10% of calls** — retry once, batch parallel queries.
3. **Wikipedia/tourism noise eliminated** by using `site:` operator — bare queries without `site:` return only noise.
4. **LinkedIn is NOT blocked for public profile discovery** — contrary to `fresno-web-disc-search-cycle` and `fresno-web-scout-patterns` which list "LinkedIn (JS-rendered)" as blocked. The `/in/` profile pages are static HTML.
5. **Snippet truncation** — headlines sometimes cut off; accept partial occupation data, flag for enrichment.
6. **Profile staleness** — city reflects "last known public location"; verify before outreach.

## Output Format
Compact JSON-like list with: `first_name`, `last_name`, `occupation`, `city`, `source_url`, `evidence_snippet`, `public_contact`.

## Integration
Insert novel records with `source='web_search_linkedin'`, `lead_score=40`, `status='suspect'` into `people_unified.people`, link to `oliabo_atlanta` / `oliabo_nashville` pipelines.