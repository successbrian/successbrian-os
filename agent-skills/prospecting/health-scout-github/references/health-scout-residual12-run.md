# Health Scout — Residual #12 Run (Aug 14, 2026)

**Summary:** 11 net-new leads inserted → 592 people / 525 emails cumulative (was 581 / 514).

## Method
Three harvest passes within one cron session:
1. `health_github_harvest.py` (residual #11 topics: CKD/stroke/thyroid/autoimmune p1 + child/maternal/hypertension/etc. page depths) → 17 raw, **4 net-new** (13 dupes).
2. Page 2–3 depth on the 4 #11 fresh angles → 6 raw, **4 net-new** (2 dupes).
3. Three brand-new angles (`gestational+diabetes+prediction`, `diabetic+retinopathy+detection`, `inflammation+prediction+machine+learning`) → 6 raw, **5 net-new** (1 dupe).

## Net-New Leads (11)

| Name | Email | Angle | Tags |
|------|-------|-------|------|
| Irtaza Ahmed | irtazaahmad2715@gmail.com | CKD prediction | health, chronic-kidney-disease |
| Zayah Nelson | zayahwork@gmail.com | child mortality | health, epidemiology |
| Sanskar Jadhav | sanskarjadhav015@gmail.com | CKD p3 | health, chronic-kidney-disease |
| Ayyan Ahmed | ayyanahmed2356@gmail.com | stroke p2 | health, stroke |
| Wei Fu | wfu30487@usc.edu | stroke p3 | health, stroke |
| Samarth Kamble | kamblesamarth04@gmail.com | thyroid p3 | health, thyroid |
| Kasi Viswanath Vegisetti | kasiviswanathvegisetti43@gmail.com | gestational diabetes | health, diabetes |
| Marienne Dosso | mariennedosso@gmail.com | gestational diabetes | health, diabetes |
| Sahithi Pilla | shivasahithipilla@gmail.com | gestational diabetes | health, diabetes |
| Aniket Diyewar | aniket.diyewar05@gmail.com | retinopathy | health, diabetes |
| Parinita Malisetty | 23r01a66x2@cmrithyderabad.edu.in | retinopathy | health, diabetes |

## Saturation Updates

**Saturated (residual #11 → rotate out):**
- `chronic+kidney+disease+prediction` p1, `stroke+risk+prediction+model` p1, `thyroid+disorder+prediction` p1, `autoimmune+disease+prediction` p1 — 13/17 raw were dupes. (Their p2–3 still yielded 4 new this run, so p4 remains untested.)

**Fresh/productive (rotate in for residual #12):**
- `gestational+diabetes+prediction` — 3/3 new p1, 39 repos. p2-3 untested.
- `diabetic+retinopathy+detection` — 2/2 new p1, **1306 repos** (large vein). p2-3 untested.
- `chronic+kidney+disease+progression` — rephrase, 26 repos, p1 untested.
- `chronic+inflammation+analysis` — rephrase, 5 repos, p1 untested.

**Dead angle caught by live smoke test:**
- `inflammation+biomarker+prediction` → `total_count=0` (zero repos). Replaced before it ever burned a cron API call.

## Pitfalls (see SKILL.md "Methodology & Pitfalls")
1. **Dedup by email, not name** — the harvest's `first_word=first/last` split doesn't match prior runs' multi-part names ("Sushree Sonali Patra" stored as first="Sushree Sonali"/last="Patra" but re-harvested as first="Sushree"/last="Sonali Patra"). Two false "new" leads this run were actually dupes.
2. **Live-smoke-test new topic strings** before committing them — one dead angle (0 repos) avoided.

## Next Run (residual #12 topics, already loaded into the script)
`gestational+diabetes+prediction` (p2-3), `diabetic+retinopathy+detection` (p2-3), `stroke+risk+prediction+model` (p4), `thyroid+disorder+prediction` (p4), plus fresh `chronic+inflammation+analysis` and `chronic+kidney+disease+progression` p1.
