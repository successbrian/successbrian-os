# Aug 27, 2026 — Meetup.com & Wellness.com Source Reliability (Fresno)

## Meetup.com — Verified 98% Noise (Aug 27, 2026)

**Tested:** 6 keywords (wellness, fitness, networking, entrepreneur, health, nutrition) × Fresno metro location, full Chrome headers, `__NEXT_DATA__` JSON extraction + recursive walk for `[A-Z][a-z]+ [A-Z][a-z]+` pattern.

**Result:** 91 candidate "names" extracted. After filtering:
- **1 real person** (Sophia Brown)
- **89 UI text fragments** like "Tribe Center", "Tollhouse Road", "The Lime", "Venue Wahoo", "Healthy Hub", "Vibe Tribe", "Tollhouse Road", "Burlesque The", "Powerful Art", "Waitlist Monthly", "Toastmasters Welcome"
- **1 manual cleanup** (Tribe Center — escaped noise filter)

**Noise patterns observed:**
- Group names: "Tribe Center", "Vibe Tribe", "Healthy Hub"
- Event titles: "Tollhouse Road", "Burlesque The", "Powerful Art"
- UI labels: "Wellness Events", "Health Wellness", "Community Holistic", "Community Building", "Theme Spiritual", "Venue Wahoo", "The Lime"
- Filter UI words: "Subject Message", "Send Cancel", "Continue Skip", "Homepage Search", "Find Events"
- Group categories: "Coaching Music", "Wellbeing Art", "Culture Science", "Education Pets"

**Mandatory noise filter (apply before insert):**
```python
NOISE_FIRST = {
    'subject','send','continue','homepage','find','groups','activities','passions',
    'fitness','outdoor','business','environment','language','dancing','coaching',
    'music','wellbeing','art','culture','science','education','pets','animals',
    'religion','spirituality','writing','family','movements','events','today',
    'tomorrow','custom','day','online','venue','within','share','every','wellness',
    'the','series','ecstatic','vibe','tollhouse','health','community','theme',
    'healthy','wise','sacred','creating','spiritual','daily','doors','between',
    'energy','love','circle','flu','shamanic','reiki','contact','core','intervals',
    'zumba','weights','club','beginners','photo','general','referral','networking',
    'person','right','tennis','these','greet','time','special','startups','cab',
    'totally','burlesque','powerful','waitlist','toastmasters','lime','wahoo',
    'our','share','photo','venue','these','meetups','you','join'
}
```

**Cleanup pattern when Meetup inserts are too noisy:**
```sql
-- 1. Identify garbage
SELECT id, first_name, last_name FROM people.people WHERE source = 'meetup_search_aug27';
-- 2. Delete FK first (pipelines), then people
DELETE FROM people.pipelines WHERE person_id IN (id_list);
DELETE FROM people.people WHERE id IN (id_list);
```

**Conclusion:** Meetup.com in cron mode yields ~1 real person per 6 keywords. **Low ROI** — only use as last resort when NPI/Meetup/orphan recon are exhausted. Aug 27: 1 lead from 6 keywords = 17% efficiency, but 98% of "leads" need cleanup.

---

## Wellness.com — Zero Real-Person Yield (Aug 27, 2026)

**Tested:** 8 categories × 6 cities = 48 pages, full Chrome headers, JSON-LD Person block extraction.

**Result:** 18 "leads" extracted — all were **business names, not persons**:
- "The Joint Chiropractic" (×6 for 6 cities)
- "Acupuncturist Fresno, CA" (category+city formatted as name)
- "Counseler Clovis, CA"
- "Chiropractor Visalia, CA"

**Root cause:** `wellness.com/find/<category>/ca/<city>` returns `application/ld+json` with `{"@type": "LocalBusiness", "name": "The Joint Chiropractic", "description": "..."}` — these are **business listings**, not individual practitioner profiles. The "name" field is the business name.

**No real-person extraction from wellness.com cron-mode curl** without clicking into individual practitioner profile pages (which require a browser session, not curl).

**Conclusion:** Wellness.com is **not a viable source** for cron-mode discovery. Skip entirely. Use NPI or `findyourtrainer.com` (which does have real individual profiles) instead.

---

## Aug 27 Cycle Result Summary

| Source | Tested | Real Leads | Efficiency |
|--------|-------:|----------:|----------:|
| NPI edge taxonomies (6 primary cities) | 701 | 4 | 0.6% |
| NPI edge taxonomies wave 2 (10 extended cities) | 536 | 73 | **13.6%** |
| Meetup.com | 91 candidates | 1 | 1.1% (after cleanup) |
| Wellness.com | 48 pages | 0 | 0% |
| Orphan reconciliation | ~150 | 139 | **93%** |

**Recommendation:** When NPI core saturates, the highest-yield activity is:
1. **Orphan reconciliation** (Pattern B) — 100-150 leads per cycle, 0 API calls
2. **NPI edge taxonomies in extended-radius cities** — 50-100 leads per cycle, ~150 API calls
3. **Skip Meetup.com and Wellness.com** in cron mode
