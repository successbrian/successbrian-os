# Health Scout — Aug 14, 2026 (4th cycle) run notes

Net-new: **9 people / 9 emails** (cumulative 636 people / 572 emails).

## Key durable technique — date-window freshness rule

`pushed:>DATE` only surfaces repos pushed *after* that date. It is **not** a fresh-repo
guarantee on its own — it just bounds recency. When a prior run already swept a window,
re-using a same-or-earlier window re-surfaces the SAME repos.

Observed this cycle:
- `pushed:>2026-08-05` → **7/10 dupes** (Will Knight, Justin Willhite, Yannis Karagiannidis,
  Roberto Pereira, Jack Antico, doris guerra, Nilotpal Bose). These were all already in DB
  from the Aug 13/14 runs that used `pushed:>2026-08-01`/`08-02`.
- `pushed:>2026-08-12` (≈2 days old) → genuinely fresh repos (GlucoseDAO/sugar-sugar,
  MBombeck/HealthLog, dimitrihilverda/glucose-display, etc.).

**Rule:** advance the date window to ~2-3 days before the current run. Never reuse a window
already swept. And ALWAYS dedup by email against `people.emails` (not name) — the email index
is what survives at 205M rows.

## Retinopathy page-depth is the last rich vein (independent of date window)

`diabetic+retinopathy+detection` has 3,188 repos. The `sort=stars` page-depth scan is
**non-date-qualified**, so it does NOT overlap the date-qualified sweeps at all — it is a
completely separate repo pool that keeps yielding even at ~100% niche saturation.

- p6 → Srujan Rai (raisrujan@gmail.com), Arman Tiwari (tiwariar279@gmail.com)
- p7 → Usama Imtiaz (osamaimtiaz677@gmail.com), Yerusu Srinivas (yerususrinivas146@gmail.com)
- p8 → Jayaram Kuchibhotla (jayaram1125@gmail.com)

Next: push p9-10 (already pointed in `scripts/health_github_harvest.py` PAGE_DEPTH_TOPICS).

## Net-new leads this run (9)

| First | Last | Email | Repo | Tag |
|-------|------|-------|------|-----|
| Giacomo | Cappon | cappongiacomo@gmail.com | DIANA-UNIPD/diana-unipd.github.io | health, diabetes, blood-sugar |
| Luke | Flaherty | flaherty.luke@yahoo.com | LukeFlaherty/myogenix-pharma | health, glp-1, weightloss |
| Jamison | Burks | jamisonhburks@gmail.com | jamisonhburks/cgm-chronobiological-features | health, blood-sugar, diabetes |
| Chhavi | Inani | cinani@tepper.cmu.edu | inanichhavi/metabo | health, diabetes, blood-sugar |
| Srujan | Rai | raisrujan@gmail.com | Srujan-rai/Diabetic_retinopathy | health, diabetes |
| Arman | Tiwari | tiwariar279@gmail.com | tiwariar7/Diabetic-Retinopathy-Detection | health, diabetes |
| Usama | Imtiaz | osamaimtiaz677@gmail.com | Usama-Imtiaz-07/Vision-Transformer-on-Diabetic-Retinopathy | health, diabetes |
| Yerusu | Srinivas | yerususrinivas146@gmail.com | YeruSrinivas/Eye-Disease-Detection-Using-Deep-Learning | health, diabetes |
| Jayaram | Kuchibhotla | jayaram1125@gmail.com | jayaram1125/Diabetic-Retinopathy-Detection-using-CNN | health, diabetes |

## Search topics used (very-recent date-qualified)

`glucose`, `diabetes+app`, `cgm`, `continuous+glucose`, `blood+sugar`, `semaglutide`,
`tirzepatide`, `glp-1`, `ozempic`, `insulin`, `inflammation`, `metabolic+health`,
`prediabetes`, `hypoglycemia`, `diabetic+retinopathy`, `nutrition+diabetes` — all with
`pushed:>2026-08-12`, `sort=updated`, `per_page=8`, top 5 repos each, commits `per_page=3`.

## Note for curator

`SKILL.md` is now at the 100K size limit (patch attempts are rejected). The cumulative
"Verified Yield" table and the many per-run "Newly Depleted" sections should be condensed
into this references/ dir per the `skill-library-maintenance` playbook. The canonical
`scripts/health_github_harvest.py` STATUS header + PAGE_DEPTH_TOPICS were already updated in-session.
