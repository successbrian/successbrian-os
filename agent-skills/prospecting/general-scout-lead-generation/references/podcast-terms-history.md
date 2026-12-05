# Podcast Terms History — General Scout

Tracks TERMS searched per run to avoid re-exhausting the same niches.

## Run Log

| Date | Terms Searched | Podcasts Found | Feeds w/ Email | Unique Emails | New Inserted | Biz-Name Rejected |
|------|----------------|----------------|----------------|---------------|--------------|-------------------|
| 2026-08-21 | 47 (original list) | ~363 | 53 | 51 | 0 | — |
| 2026-08-24 | 47 (same list) | 363 | 53 | 51 | 0 | — |
| 2026-08-26 | 47 (same list) | 363 | 53 | 51 | 0 | — |
| 2026-08-27 | 20 (new TERMS: HVAC business owner, plumbing contractor, electrical contractor, roofing company, pool service business, pressure washing business, tree service company, junk removal business, appliance repair, locksmith business, moving company, storage facility owner, self-storage investor, car wash owner, laundromat owner, vending machine operator, ATM route owner, billboard landlord, cell tower landlord, solar farm landowner) | 339 podcasts checked | 41 | 40 | 36 | — |
| 2026-08-28 | 48 (trade niches added: home inspection, pest inspection, termite control, mold inspection, radon testing, well water testing + prior 42 untouched niches) | 746 unique feeds | 542 | 542 | 69 | — |
| 2026-08-29 (morning) | 37 (medical/legal/trades/finance/aviation/food/service) | 758 unique feeds | 519 | 519 | 0 | 50 |
| 2026-08-29 (fresh 0827) | 56 (rotated: food/cooking, crafts, outdoor, music, storytelling, wellness, biz, education, tech — NONE in prior sets) | Partial: ~300+ so far | 100+ | 100+ | TBD (run interrupted) | TBD |
| **2026-08-29 (Round 1)** | **28** (mental health, elder care, nursing, pharmacy, physical therapy, counseling, therapy, optometry, osteopathy, dermatology, cardiology, pediatrics, family law, tax, insurance, mortgage, investment, crypto, real estate, tattoo, chef, restaurant, bakery, wedding, event planning, travel, parenting, comedy) | **73 new leads** | — | — | **73** | — |
| **2026-08-29 (Round 2)** | **42** (medical specialties, legal niches, consulting, real estate, beauty, food, education) | **85 new leads** | — | — | **85** | — |
| **2026-08-29 (Round 3)** | **40** (medical sub-specialties, legal niches, trades, tech, creative, pet, food, education) | **447 new leads** | — | — | **447** | — |
| **2026-08-29 (Round 4)** | **40** (health sub-specialties, legal, trades, tech, business, creative, pet, food) | **430 new leads** | — | — | **430** | — |

## Note for 2026-08-27
First run (earlier 08-27): podcast script was killed after processing the first three terms (HVAC business owner, plumbing contractor, electrical contractor) due to exceeding the cron job time limit. Second run (later 08-27): full 20-term sweep completed — 339 podcasts checked, 41 feeds with email, 40 unique emails, 36 new inserts. Yield is ~36 per 20-term rotation (89% found:insert) — these business/trades niches are now LOW yield, consistent with prior saturation. Consider rotating to genuinely untried niches or relying on the licensing-board method as primary engine going forward.

## Aug 29 Morning Conclusion — TERM SET EXHAUSTED (NOT METHOD EXHAUSTED)
The morning run (37 niches: medical/legal/trades/finance/aviation/food/service) returned 0 new inserts. 519 unique emails found but ALL already in DB. 50 business-name rejections (~9.6% of email-bearing feeds) — confirms guard is essential. **This term set is exhausted.**

## Aug 29 Fresh 0827 Run — YIELD RESTORED BY ROTATION + DOMAIN WIDENING
The fresh 0827 script (`general_scout_podcast_fresh_0827.py`) uses 56 **rotated terms** (food/cooking, crafts, outdoor, music, storytelling, wellness, biz, education, tech — zero overlap with prior sets) AND **widened the personal-domain filter** to accept `.org` and custom domains (blocklist approach: reject role prefixes + hosting domains only). Early partial output shows active yield across music (ambient 11, lofi 8, house 5, techno 5, drum & bass 5), storytelling (ghost stories 8, paranormal 8, true crime 3), hobby/outdoor (archery bowhunting 4, bird hunting 2, pickle making 3), wellness (meditation 4, vocal coach 4), and creative biz (songwriting 7). **Method is NOT dead — term rotation + domain filter widening restores yield.** See `references/aug29-fresh-0827-run.md` for full partial results.

## 2026-08-29 Four-Round Deep Podcast RSS Run (NEW — DO NOT RE-USE)

### Round 1 (general_scout_podcast_rss_newterms_0829.py) — 28 fresh health/wellness/professional/home-services terms
- **Terms**: 28 (mental health, elder care, nursing, pharmacy, physical therapy, counseling, therapy, optometry, osteopathy, dermatology, cardiology, pediatrics, family law, tax, insurance, mortgage, investment, crypto, real estate, tattoo, chef, restaurant, bakery, wedding, event planning, travel, parenting, comedy)
- **Results**: 73 new leads inserted
- **Duration**: ~15 min

### Round 2 (general_scout_podcast_rss_round2_0829.py) — 42 medical/legal/business/real-estate/beauty/food/education terms
- **Terms**: 42 (medical specialties, legal niches, consulting, real estate, beauty, food, education)
- **Results**: 85 new leads inserted  
- **Duration**: ~25 min
- **Note**: RESULT_LIMIT=100 (4x original 25) for deeper iTunes coverage

### Round 3 (general_scout_podcast_rss_round3_0829.py) — 40 medical sub-specialties/legal niches/trades/tech/creative/pet/food/education terms
- **Terms**: 40 (oncologist, hematologist, endocrinologist, gastroenterologist, nephrologist, pulmonologist, allergist, immunologist, rheumatologist, urologist, ophthalmologist, otolaryngologist, neonatologist, pediatric surgeon, plastic surgeon, anesthesiologist, intensivist, hospitalist, clinical pharmacist, family law, divorce, bankruptcy, workers comp, landlord-tenant, real estate attorney, tax attorney, military lawyer, juvenile lawyer, appellate lawyer, electrician, plumber, carpenter, HVAC, roofer, painter, landscaper, general contractor, handyman, software engineer, data scientist, cybersecurity, IT consultant, cloud architect, DevOps, product manager, startup founder, entrepreneur, small business owner, graphic designer, web designer, interior designer, fashion designer, photographer, videographer, author, composer, voice actor, personal trainer, veterinarian, dog trainer, cat behaviorist, barista, sommelier, chef, restaurant owner)
- **Results**: 447 new leads inserted
- **Duration**: ~45 min
- **Note**: RESULT_LIMIT=100, 3,270 podcasts checked

### Round 4 (general_scout_podcast_rss_round4_0829.py) — 40 health sub-specialties/legal/trades/tech/business/creative/pet/food terms (continuation)
- **Terms**: 40 (oncologist, hematologist, endocrinologist, gastroenterologist, nephrologist, pulmonologist, allergist, immunologist, rheumatologist, urologist, ophthalmologist, otolaryngologist, neonatologist, pediatric surgeon, plastic surgeon, anesthesiologist, intensivist, hospitalist, clinical pharmacist, family law, divorce, bankruptcy, workers comp, landlord-tenant, real estate attorney, tax attorney, military lawyer, juvenile lawyer, appellate lawyer, electrician, plumber, carpenter, HVAC, roofer, painter, landscaper, general contractor, handyman, software engineer, data scientist, cybersecurity, IT consultant, cloud architect, DevOps, product manager, startup founder, entrepreneur, small business owner, graphic designer, web designer, interior designer, fashion designer, photographer, videographer, author, composer, voice actor, personal trainer, veterinarian, dog trainer, cat behaviorist, barista, sommelier, chef, restaurant owner)
- **Results**: 430 new leads inserted
- **Duration**: ~35 min
- **Note**: RESULT_LIMIT=100, 3,270 podcasts checked

**TOTAL SESSION: 1,035 new podcast-rss leads across 4 rounds (160 terms, 100 results/term)**

---

## Current TERMS List (Aug 29 Fresh 0827 — ACTIVE, DO NOT RE-USE YET)

```python
# Food/cooking (personal)
pickle making, canning preserving, kombucha brewing, cheese making,
fermentation, urban garden, greenhouse gardening, sustainable living,
tiny house, skoolie, van conversion, bus conversion,
# Crafts
wood turning, journaling, crochet pattern, knitting pattern, quilting modern,
weaving, soap making, candle making, pottery wheel,
letterpress, block printing, screen printing, natural dye,
embroidery, sewing pattern, costume design, doll making,
# Outdoor
rock climbing podcast, mountaineering, paddling, kayaking touring,
fly fishing, spey casting, saltwater fishing, whale watching,
hunting whitetail, bird hunting, turkey hunting, archery bowhunting,
# Music
classical guitar, fingerstyle guitar, jazz piano, jazz saxophone,
blues harmonica, singing lessons, vocal coach, opera singer,
songwriting podcast, lyric writing, music production, mixing mastering,
electronic music production, ableton, fl studio,
house music, techno, drum and bass, ambient music, lofi,
# Storytelling
true crime, paranormal, ghost stories,
# Wellness (NOT NPI)
meditation podcast, yoga nidra, breathwork, somatic experiencing,
somatic therapy, reiki practitioner, crystal healing, tarot reading,
astrology podcast, human design, enneagram, attachment theory,
# Biz (real people)
amazon fba, shopify dropshipping, etsy seller, etsy shop,
real estate investing, house hack, brrrr, airbnb host,
property management, landlord tips, short term rental,
rv rental business, glamping, wedding venue, event planner,
# Education
doula, midwifery, lactation consultant, sleep consultant,
tutoring business, private tutor, homeschool mom, unschooling,
montessori, waldorf, classical education,
# Tech
indie hacker, solopreneur, bootstrapped, micro saas, no code,
```

## Exhaustion Status (Aug 29 2026)

**PODCAST-RSS: TERM SETS EXHAUSTED, METHOD STILL VIABLE** — The original 47-term set (Aug 21), the 20-term trades set (Aug 27), and the 37-term professional set (Aug 29 morning) are all exhausted. However, the fresh 0827 rotated 56-term set with widened domain filter IS producing new leads. Do NOT re-run exhausted term sets. Rotate to genuinely new niches + widen domain filter for continued yield.

## Next Steps for Podcast Discovery
- [ ] Complete fresh 0827 run and capture final insert count
- [ ] Explore Listen Notes API or Podcast Index as alternative podcast sources
- [ ] Geographic iTunes expansion: search by city/state for locally-focused podcasts
- [ ] Cross-reference podcast feeds against `people_unified.people` email field for new-to-us contacts
- [ ] Archive exhausted term sets; keep rotating fresh niches with blocklist domain filter
- [ ] Licensing-board remains primary engine; podcast RSS is supplementary