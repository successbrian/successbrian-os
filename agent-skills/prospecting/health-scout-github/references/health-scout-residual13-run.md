# Health Scout — Residual #13 Run (Aug 14, 2026 — 2nd cycle)

**Summary:** 8 net-new people, 9 emails inserted → 600 people / 534 emails cumulative (was 592 / 525).

## Method
Single harvest pass, fresh p1 angles + remaining page depths from residual #12 "Next Run":
- `chronic+inflammation+analysis` (p1) + `chronic+kidney+disease+progression` (p1) — the two fresh rephrase angles.
- `gestational+diabetes+prediction` p2–3, `diabetic+retinopathy+detection` p2–3, `stroke+risk+prediction+model` p4, `thyroid+disorder+prediction` p4.

35 API calls (core+search combined). 10 raw leads → 8 net-new after dedup (1 dupe: Shubham Tiwari; Rishi Swethan's 2 commit emails merged into one person).

## Net-New Leads (8 people / 9 emails)

| Name | Email | Angle | Tags |
|------|-------|-------|------|
| Md Imran Hasan | mhasa02@jaguar.tamu.edu | chronic inflammation (HIV-linked) | health, inflammation, hiv |
| Keita Okano | CAB285941@gmail.com | chronic inflammation (skin IL17) | health, inflammation |
| Prabin Bagale | prabinbagale08@gmail.com | gestational diabetes p3 | health, diabetes, gestational-diabetes |
| Rishi Swethan | rishiswethan.c.r@gmail.com (+ .s.c.r.) | retinopathy p2 | health, diabetes, diabetic-retinopathy |
| Felix Sonntag | felix.sonntag@outlook.com | retinopathy p2 | health, diabetes, diabetic-retinopathy |
| Soumith Chintala | soumith@gmail.com | retinopathy p3 | health, diabetes, diabetic-retinopathy |
| Akash Mehra | mehra.akash@gmail.com | retinopathy p3 | health, diabetes, diabetic-retinopathy |
| Shotaro Ishihara | shotaro.ishihara@nex.nikkei.com | retinopathy p3 | health, diabetes, diabetic-retinopathy |

DB IDs: 236934975–236934982.

## Saturation Updates

**Depleted this run (rotate out):**
- `chronic+kidney+disease+progression` p1 — 8 repos, 0 leads (2 non-health: Pediatric_CKD + egfr/ckd-stage repos).
- `stroke+risk+prediction+model` p4 — 0 new (empty/filtered).
- `thyroid+disorder+prediction` p4 — 1 raw (Shubham Tiwari) = dupe.

**Thinning:**
- `chronic+inflammation+analysis` p1 — 7 repos, 2 new, 1 non-health. Small vein, mostly consumed.
- `gestational+diabetes+prediction` p2–3 — 1 new (Prabin Bagale p3). Thinning.

**Still yielding (push deeper next run):**
- `diabetic+retinopathy+detection` — **3188 repos (huge vein)**. p2–3 yielded 5 new. Push p4–5.

## Pitfalls observed
- `Md` passed the name filter (not in honorific set) — normalized to first="Md Imran"/last="Hasan".
- Rishi Swethan had two commit emails (`.c.r.` and `.s.c.r.`) — merged to one person, both emails inserted.

## Next Run (residual #14)
- `diabetic+retinopathy+detection` p4–5 (3188 repos, still rich).
- `gestational+diabetes+prediction` p4–5 (89 repos, thinning but alive).
- Fresh inflammation angles needed — inflammation is a core task keyword but GitHub vein is thin (biomarker+prediction=0, chronic+inflammation now consumed).
