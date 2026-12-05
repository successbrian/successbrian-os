# intently.co Phoenix / Scottsdale / Mesa AZ Probe — Cycle #486 (2026-08-20)

> ⚠️ **STALE — RESOLVED IN #487 (2026-08-20).** Every lead listed below was
> ALREADY deployed in cycles #476-#482 (lead IDs #4613-#4649). Do NOT deploy
> from this file. The #486 cycle mislabeled these as "fresh deployable" without
> dedup-checking; the #487 heartbeat caught it (all 20 emails/domains returned
> deployment-row hits). See the CYCLE #487 block in leads-found.md for the
> correction and the actual fresh inventory (Minneapolis sync-gap-repair batch,
> Brookings SD chiro cluster, pastor mcason Atlanta, 3 held Denver/ABQ).

Probed the 3 fresh AZ metros (zero prior deployment) at the end of #486 after
deploying the 10 SLC/ABQ carry-forward holds. All three metros are LIVE.

## Yield map (Cycle #486 probe)

| Metro / Category | Cards | Deployable | Verdict |
|------------------|-------|-----------|---------|
| Phoenix / Chiropractor | 6 | 0 | DEAD -- all catch-all/corporate |
| Phoenix / Massage | 5 | 1 (flagged) | THIN + contamination |
| Phoenix / Personal Trainer | 12 | 5 (2 flagged) | GOOD |
| Scottsdale / Chiropractor | 10 | 3 | RICH |
| Scottsdale / Massage | 7 | 4 | RICH |
| Scottsdale / Personal Trainer | 12 | 4 (1 corporate) | GOOD |
| Mesa / Chiropractor | 9 | 1 | THIN |
| Mesa / Massage | 9 | 4 (2 dupes) | GOOD |
| Mesa / Personal Trainer | 8 | 2 | THIN |

## Fresh deployable pool for #487 (Grade A/B, non-catchall)

### Scottsdale (richest metro)
- kltsecrest@cox.net (Secrest Family Chiropractic, secrestfamilychiropractic.com, 480-994-4411) -- A/B (cox.net personal)
- azbackdoc@aol.com (Arizona Chiropractic, arizona-chiropractic.com, 480.607.4436) -- B
- josephdebruin@gmail.com (DeBruin Chiropractic, debruinchiropractic.com, 480-946-4476) -- B
- doc@thegetwellcenter.com (The Get Well Center, thegetwellcenter.com, 480-575-5255) -- A
- danklausnerlmt@gmail.com (Massage Therapy For You, massagetherapyforyou.com) -- B
- anapbm@gmail.com (Bodies in Balance Advanced Muscular Therapy, scottsdalemedicalmassage.com) -- B
- jcat2210@gmail.com (Arizona Massage & Neuromuscular Therapy, azmassagetherapy.com, 480-216-9861) -- B
- wholehealthfn@gmail.com (Whole Health Personal Training, whpersonaltraining.com) -- B
- lucas@lucas-james.com (Lucas James Personal Training, lucasjamespersonaltraining.com) -- A
- iamfitness@aol.com (Basic Training Scottsdale, basictrainingscottsdale.com, 480-874-8008) -- B

### Phoenix (personal trainer rich)
- hannah@formfittrainers.com (Form Fitness, formfittrainers.com) -- A
- sarah@trainatphoenix.com (Phoenix Training & Nutrition, trainatphoenix.com) -- A
- katie@yourstrengthaz.com (Your Strength AZ, yourstrengthaz.com) -- A
- tgthegymphoenix@gmail.com (The Gym Phoenix, tgthegymphoenix.com, 602-892-5249) -- B

### Mesa
- reedchiroaz@hotmail.com (Reed Chiropractic, chiropractorintempeaz.com, 480.785.1355) -- B
- marcybazanlmt@gmail.com (Marcy Bazan Massage Therapy, marcybazanlmt.com) -- B
- backfxr@yahoo.com (De La Fe Chiropractic, backfxr.com, 480-507-3380) -- B
- zunigae37@gmail.com (EZ Personal Training, ezpersonaltraining.com, 520-216-0397) -- B
- myfitstop@gmail.com (The Fit Stop, personaltrainermesaaz.com, 480-898-7280) -- B

## Contamination / skip flags

- phoenixmassagetherapy@yahoo.com -- Phoenix Massage page, but phone is (615)
  Nashville TN -- cross-metro contamination, FLAG.
- was@qualys.com -- Qualys (security vendor) on Phoenix PT page -- DROP.
- northscottsdale@ltfinc.onmicrosoft.com -- Life Time corporate domain -- DROP.
- "The Salvation Army Kroc Center Phoenix" -- nonprofit -- DROP.

## Dedup notes

- jcat2210@gmail.com appears on BOTH Scottsdale AND Mesa massage pages (same
  supplier listed in two metros) -- deploy once.
- anapbm@gmail.com appears on BOTH Scottsdale AND Mesa massage pages -- deploy
  once.

## #487 target (ordered)

1. SCOTTSDALE -- deploy Grade A first (doc@thegetwellcenter, lucas@lucas-james,
   kltsecrest) then Grade B (azbackdoc, josephdebruin, danklausner, anapbm,
   jcat2210, wholehealthfn, iamfitness). Richest AZ metro (~10 deployable).
2. PHOENIX -- personal trainer Grade A (hannah, sarah, katie) + B (tgthegym).
3. MESA -- 5 Grade B (reedchiro, marcybazan, backfxr, zunigae, myfitstop).
4. DENVER + ABQ -- 3 held Grade B (legionirongym, bohanpttraining, megnconsulting).
5. Psychology Today 77 reserves fallback.
