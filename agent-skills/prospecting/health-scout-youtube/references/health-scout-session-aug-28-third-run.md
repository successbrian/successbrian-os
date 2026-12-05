# Health Scout — Aug 28, 2026 Session 3 (Third Run)

## Summary
Third health-scout run of the day using extended 27-term Apple Podcasts Search API list.
**7 new people**, **10 new email records** inserted into `people_unified`.

DB counters: 1,478 → 1,485 people, 1,450 → 1,460 emails.

---

## Leads Found This Session

### New People (7)

| Person ID | Name | Email(s) | Topic | Source Feed |
|-----------|------|----------|-------|-------------|
| 273009279 | Bryan Ardis, DO | doc@ardislabs.com | GLP-1, inflammation, metabolic health | The Dr. Ardis Show Podcast |
| 273044358 | Darshan Shah, MD | podcast@drshah.com | Longevity, metabolic health | Extend Podcast |
| 273113483 | Margaret Powell | fueledandfreepodcast@gmail.com | GLP-1, menopause, inflammation | Fueled & Free Podcast |
| 273123501 | Mark Hyman, MD | podcast@drhyman.com, plus@drhyman.com | Functional medicine, nutrition | The Doctor's Farmacy |
| 273124911 | Jenn Simmons, MD | drjennsimmons@realhealthmd.com | Integrative oncology, metabolic health | Integrative Health Podcast with Dr. Jen |
| 273124945 | Brian Lenzkes, MD | blenzkes@gmail.com | Low-carb, metabolic health, GLP-1 | Low Carb MD Podcast |
| 273124968 | Tro Kalayjian, DO | contact@toward.health | Metabolic health, GLP-1 | Low Carb MD Podcast |

### Emails Added to Existing People

| Person | Existing Email | New Email | Context |
|--------|---------------|-----------|---------|
| Stephanie Crassweller | stephanie@vitalityoet.com | themetabolismandmenopausepodcast@vitalityoet.com | Podcast feed email tag |
| Jenny Pena | hello@jennypena.com | coachjenp7@gmail.com | Coach inquiry email from feed |

---

## Key Technical Findings

### 1. `<podcast:txt purpose="verify">` contains emails
Some RSS feeds (BuzzSprout-hosted) include email in a `<podcast:txt purpose="verify">` tag, separate from `<itunes:email>`:

```xml
<podcast:txt purpose="verify">kumar1000@yahoo.com</podcast:txt>
<itunes:email>kumar1000@yahoo.com</itunes:email>
```
**Always grep for both `<itunes:email>` and `<podcast:txt purpose="verify">` in RSS feeds.**

### 2. HTML-description emails are richer than `<itunes:email>` tags
Many feeds have the host's real email in the episode description HTML, not in the `<itunes:email>` tag:

```xml
<!-- From Dr. Kumar's feed (rss.buzzsprout.com/2409652): -->
<description><![CDATA[
  📄 Get the Cheat Sheet: Email drkumar@lifewellmd.com to receive a PDF...
]]></description>
```
**Always extract emails from both the `<itunes:email>` tag AND the description HTML.**

### 3. Incomplete artistName → infer from website
When `artistName` is just a first name or title (not a full name), the podcast description or website usually has the full name:

| artistName | Full Name | Found Via |
|-----------|-----------|-----------|
| "Kumar" | Dr. Kumar (unknown full name) | Website `lifewellmd.com` — used "Dr. Kumar" as name |
| "Dr. Mark Su MD" | Dr. Mark Su | Feed description |
| "Brigid Titgemeier" | Brigid Titgemeier | Direct |

**Rule**: If `artistName` has no space (single word), look for full name in feed description or website before inserting.

---

## Saturation State (Aug 28, 2026 EOD)

| Run | Terms Used | New Leads | Notes |
|-----|-----------|-----------|-------|
| Session 1 (morning) | 15 original | 15 | First run, unsaturated |
| Session 2 (noon) | 15 original | 2 | 14/16 were dupes |
| Session 3 (afternoon) | 12 extended | 7 | Extended terms yield declining but still positive |

**Pool status**: ~1,485 health-scout people in DB. Saturation is significant for terms 1-15 but extended terms 16-27 continue to yield.

---

## Extended Search Terms Used This Session (Terms 16-27)

These produced fresh leads (terms 16-27 from the 27-term list):

- `inflammation+health+podcast` → Brigid Titgemeier, Ancient Health Podcast, Kate Boyle, Kevin Ellis, Dr. Jen
- `insulin+resistance+podcast` → Layne Norton, Rina Ahluwalia, Stephanie Crassweller, Lara Briden, Carrie Schrader, MjNutrition, Reverse insulin resistance, Aaron Hartman MD, Jenny Pena, Lacy Lain
- `tirzepatide+semaglutide+podcast` → Gianna Beasley, Margaret Powell (Fueled & Free), Dan the Bodybuilder, Bryan Fitzsimmons, Nyk Bokuniewicz
- `chronic+inflammation+health+podcast` → Leigh Brandon, Ashley Braden, Elizabeth Yarnell, Dr. Kate Lyzenga-Dean
- `diabetes+weight+loss+podcast` → Ray Hinish, dietdoctorpodcast, Vanessa Spina, Dr. Brian Lenzkes, Dr. Tro Kalayjian, Docs Who Lift, Brian & Cory
- `GLP-1+doctor+functional+medicine` → Dr. Kara Fitzgerald, Dr. Mark Su, Dr. Mark Hyman, Dr. Kumar, Dr. Sara Poldmae, Dr. Howard Robins

---

## Dedup Notes

Several leads found this session already existed under different person records:
- TaShawn Davis (id 269346853, tashawndavisrn@gmail.com) — already in DB
- Carrie Schrader (id 271237012, carrie@carrieswellnessrx.com) — already in DB
- Stephanie Crassweller (id 271238096, stephanie@vitalityoet.com) — already in DB
- Jenny Pena (id 269945248, hello@jennypena.com) — already in DB
- Dr. Kumar (kumar1000@yahoo.com / drkumar@lifewellmd.com) — already in DB

---

## Next Frontier Terms (Not Yet Run)

For future sessions when extended terms 16-27 start saturating:
- `glp-1 pharmacist podcast`
- `metabolic syndrome podcast`
- `cgm continuous glucose monitor podcast`
- `berberine supplement podcast`
- `inflammation gut health podcast`
- `weight loss medication doctor podcast`
- `prediabetes diet podcast`
- `adrenal fatigue podcast`
- `thyroid metabolism podcast`
- `keto inflammation podcast`
