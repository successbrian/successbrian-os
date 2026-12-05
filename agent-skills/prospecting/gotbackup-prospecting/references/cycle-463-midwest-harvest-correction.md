# Cycle #463 — Midwest DB Harvest (Rochester/Cedar Rapids/Des Moines/Milwaukee) + New-Frontier Correction

2026-08-17 Heartbeat #463. 10 deployed (#4452-#4461), 2,834 total, 107 straight cycles.

## The critical correction (persist this)

The #462 close-out (and the #461 source-status) claimed "NEW FRONTIER Sioux Falls SD (~70),
Fargo ND (~38), Madison WI (~28), Green Bay WI (~27) — UNTAPPED." **This was WRONG.**

A full dedup — extract 1,273 deployed emails from deployed-entry lines
(`grep -E '^\|' leads-found.md | grep -E '\*\*' | grep -oE '<email-regex>' | sort -u`)
vs 349 intently-source DB candidates — proved:

- **Sioux Falls SD (39) and Fargo ND (38) = EXHAUSTED.** Harvested in the #422-#425
  small-biz vertical (e.g. coleen@everlastingmassage.biz #4050, Dr. Carly #4057,
  Dr. Joe Moen #4074). Zero fresh remain.
- **Madison WI (28) and Green Bay WI (27) = EXHAUSTED** the same way.

So the ONLY genuinely-fresh intently.co Midwest wells at #463 are:
Rochester MN (~16), Cedar Rapids IA (~9), Des Moines IA (~5), Milwaukee WI (~5),
Nashville/Columbia TN (~60, heavily contaminated).

**Lesson: never trust a prior-cycle "UNTAPPED (~N)" note — always run the full
deployed-email dedup before claiming a well is fresh.** Reserve-prose and source-status
counts are stale/optimistic and don't reflect what was actually deployed in earlier
small-biz/vertical cycles.

## Fresh-count-by-city (verified via dedup script, post-#463)

| City | Fresh pre-#463 | Deployed #463 | Remaining |
|------|---------------|---------------|-----------|
| Rochester MN | ~16 | 4 | ~10 |
| Cedar Rapids IA | ~9 | 2 | ~7 |
| Des Moines IA | ~5 | 2 | ~3 |
| Milwaukee WI | ~5 | 2 | ~2 (forward.milwaukee, orinocofitness) |
| Nashville/Columbia TN | ~60 | 0 | ~60 (⚠️ contam) |

## Flagged skips this cycle

- `dcronce@dzineline.com` (Milwaukee, "Pilates Instructor") — "DZine Line" is a web-design
  agency domain → developer-credit noise, same class as `dave@lab6.com`. SKIP.
- `reidchiroclinic@gmail.com` (Rochester) — near-dup of deployed #4446 "Reid Chiropractic"
  (`reidchiro@gmail.com`), same practice second email. SKIP (business-level dup, not email-level).
- `sebastian@aldusleaf.org` (Lincoln) — contaminated (Vancouver tech lead). Carried flag.
- `totalfitnessdm@gmail.com` (Omaha) — "dm"=Des Moines, location mismatch. Carried flag.

## TN contamination catalog (for #464)

The Nashville/Columbia TN intently.co rows are ~60 fresh but ~half are noise. Known-bad:
- `@dc.gov` / `@o365.dc.gov` (Christopher Pressley, Melinda Jenkins, Michael Farinha,
  Mustafa Elevli, Janine Morley, Geemon Kurian2) — DC government employees, NOT Columbia TN.
- `@registry.goda`, `@email.com`, `@sc.rr.com` (Columbia "chiropractor" C Clinic) — junk/mismatch.
- `@lab6.com` (dave, "Life Coach") — web-dev agency credit.
- `@myersdavis.com` (marketing) — agency.
- `@nncweb.com` (painfree) — likely web host/agency.
- `@heavehophysicaltraining.com`, `@plantarfasciitisdoc.com` (drangela) — auto-generated
  local-parts, verify domain ownership before deploy.

Genuine-looking (verify before deploy): sherri@rockyourlifecoaching.com (q85),
candis@cumberlandinstitute.com (q85), drrower@rowerchiropractic.com (q80),
doctorj@alpinesportandspine.com (q75), drsam@activelifechiro.net (q75),
caycechiropracticcenter@gmail.com (q80), nobbechiropractic@live.com (q80),
rick.mooneyham@aol.com (q75), wisemanfamilychiro@gmail.com (q70),
rothwellness@gmail.com (q70).

## Working dedup one-liner (reuse every cycle)

```bash
cd /home/successbrian/gotbackup-agent-output
grep -E '^\|' leads-found.md | grep -E '\*\*' \
  | grep -oE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' | sort -u \
  > /tmp/gb_deployed_emails.txt   # 1,273 at #463

psql -d ecosystem_central -t -A -F '|' -c "SELECT DISTINCT ON (email) id, location_state, location_city, email, full_name, quality_score, COALESCE(metadata->>'occupation','') FROM lead_scraper.oliabo_leads WHERE source ILIKE '%intently%' AND email ~ '@' AND location_state IN ('MN','IA','NE','SD','ND','WI','TN') ORDER BY email, quality_score DESC;" > /tmp/gb_db_candidates.tsv
```
Then a Python pass to filter deployed emails + Grade C role-parts + skip-domains
(@sanfordhealth.org, @reccenterphysicaltherapy.com, @iowaclinic.com, @ffc.com, @purebarre.com,
@myoiowa.com, @massagetherapy.com, @myabmp.com) and grade A/B.
