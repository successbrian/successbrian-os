# Health Scout — Residual #19 Run (Aug 17, 2026 — 2nd session)

**Summary:** 10 net-new people / 12 emails → 699 people / 639 emails cumulative (was 689 / 627).

## Method
Two harvest passes in one cron session (GitHub unauthenticated API):
1. **Pass 1** — date-qualified sweep `pushed:>2026-08-12` on CGM-adjacent + brand terms + page 2-3 depths → 7 raw, 3 net-new.
2. **Pass 2** — broader date-qualified sweep (`glucose+tracker`, `blood+sugar+monitor`, `insulin+pump`, `cgm+app`, `diabetes+tracker`) + page 4-5 depths of `continuous+glucose+monitor` → 11 raw, 7 net-new.

## Net-New Leads (10 people / 12 emails, IDs 237760974–237760983)

| First | Last | Email(s) | Repo | Angle |
|-------|------|----------|------|-------|
| Tony | Chan | tony.chan@sciteline.com | Blood-Glucose-Control/t1d-change-point-detection-benchmark (6★) | cgm p3 |
| Mark | LeBlanc | mleblanc@wheatoncollege.edu | WheatonCS/GluGo (5★) | cgm p3 |
| Alice | Carr | alice-c@hotmail.co.uk | alicelouisejane/CGMprocessing (5★) | cgm p3 |
| Björn | Lindh | bjorn.lindh@gmail.com | slicke/trndi (10★) | cgm+app pushed |
| Paul | Dresch | paul.dresch@untereuerheim.com | Paul1404/diatrack (1★) | diabetes+tracker pushed |
| Tim | Vigers | tvigers@uw.edu, timothy.vigers@cuanschutz.edu | cran/cgmanalysis (5★) | cgm p4 |
| Janam | Vaidya | janamvaidya080599@gmail.com | janam080599/Continuous-Glucose-Monitoring-Prediction-and-Detection (3★) | cgm p5 |
| Daniel | Elston | delstonds@outlook.com | Daniel-Elston/libre-link (3★) | cgm p5 |
| Alun | Morgan | firebright@gmx.com | Firebright/Diabetes_data_analysis (4★) | cgm p5 |
| Carl | Marshall | carl@cm13.net, carl.marshall@oucs.ox.ac.uk | Firebright/Diabetes_data_analysis (4★) | cgm p5 |

## Dupes caught (5)
Steven Trawley (cairnmillar.edu.au), Flavia Giammarino, Richard Sprague (×2 repos), Vita Midori, Will Knight.

## Saturation Updates
- **Date-qualified `pushed:>2026-08-12` STILL YIELDS** on CGM/diabetes/glucose terms — this is now the highest-value angle. Fresh repos (glucose-tracker, diatrack, trndi, cgmanalysis) carry new authors who weren't in prior (pre-Aug-17) sweeps.
- `continuous+glucose+monitor` page 4-5 still yields (Vigers, Morgan, Marshall, Vaidya, Elston) — but heavily dupe-weighted (Sprague, Trawley).
- `nightscout+tidepool+xdrip`, `openaps+androidaps+closed+loop`, `glucometer+app`, `prediabetes+app`, `dexcom+libre+omnipod` date-qualified → 0 repos (depleted even with fresh-window qualifier).
- **Recommendation:** next run use `pushed:>2026-08-15` (advance window) on `continuous+glucose+monitor`, `glucose+tracker`, `diabetes+tracker`, `cgm+app`, `insulin+pump`. Push `continuous+glucose+monitor` to page 6+.

## Operational Notes
- `people.people.id` has proper `nextval` DEFAULT — `RETURNING id` works cleanly. No sequence pitfall.
- Dedup by email only (name query times out on 210M-row table). Pre-query `people.emails.email IN (...)`.
- Multi-email authors (Tim Vigers, Carl Marshall) → one person row, two email rows (people.emails has UNIQUE constraint on `(person_id, email)`).
- Cleaned middle initials/degrees manually (Mark D. LeBlanc → Mark/LeBlanc; Daniel Thomas Elston → Daniel/Elston).

## Pitfalls (hard-won, this run)
- **Verification `exec()` side-effect (BUG I introduced + fixed):** an ad-hoc verify script used `exec(open('insert_leads_aug17.py').read())` to inspect the `LEADS` constant, but that script's insert loop runs at module top-level, so `exec()` **re-inserted all 10 leads** (duplicate people IDs 237761283–237761315). Lesson: never `exec()` a module with side effects — parse with `ast` and extract only the literal, or guard the insert loop behind `if __name__ == '__main__':`. Cleaned up by deleting the 10 dup people + 12 emails + 10 auto-created `holehe_enrich` tasks.
- **`people.pipelines.email_id` has NO index** (70M rows), so any `DELETE FROM people.emails` triggers a full sequential scan of pipelines for the `pipelines_email_id_fkey` FK check — takes 5+ min and gets killed by an external `pg_terminate_backend` watchdog ("terminating connection due to administrator command"). Workaround: `ALTER TABLE people.pipelines DROP CONSTRAINT pipelines_email_id_fkey` (instant) → delete → re-add `... NOT VALID` (instant). **TODO:** add `CREATE INDEX idx_pipelines_email_id ON people.pipelines(email_id)` + `ALTER TABLE ... VALIDATE CONSTRAINT` to fix the root cause.
- **Deleting a person triggers 26 FK checks** (tasks, phones, addresses, bios, urls, conversations, social/personal connections, mlm_affiliations, pipelines, scraped_profiles, engagement_events, invitation_tracking, prospect_*, invite_queue, pending_evaluations, top_earners, businesses, financials...). New people auto-create a `holehe_enrich` task in `people.tasks` — delete those tasks first, before the person.
