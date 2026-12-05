# Health Scout — Aug 21 run

~100% saturated niche. Web search (Reddit/Twitter/health forums) re-confirmed dead this cycle — `web_search` for "GLP-1 Ozempic blood sugar inflammation" returned only Cleveland Clinic / Drugs.com / GoodRx / CMS reference pages, zero individual contacts. Reddit login-walled, X rate-limited, HealthUnlocked auth-required. Pivoted to GitHub retinopathy page-depth vein (last productive source).

**Depths mined:** `diabetic+retinopathy+detection` p26-28 (p26 was the 504-retry from Aug 20), `diabetic+retinopathy+segmentation` p15-18 (p15-16 504-retry), `diabetic+retinopathy+classification` p14-15. sort=stars, per_page=8.

**Result: 10 raw → 7 net-new** (3 email-dupes skipped pre-insert). 51 API calls.

New leads (DB IDs 245356817–245356823):
| Name | Email | Repo |
|------|-------|------|
| Suraj Singh | surajsingh98450@gmail.com | suraj038/Diabetic-Retinopathy-Detection-WebApp |
| Kunal Hinduja | kunalhinduja2002@gmail.com | Willy-Wonkaa/Vessel-Segmentation-for-Diabetic-Retinopathy-using-ROSSAA |
| Omolewa Davids | omolewa.davids@gmail.com | omolewadavids/Diabetic-Retinopathy-Classification |
| Sara Qarab | sarahqr20@gmail.com | saraqarab/diabetic-retinopathy-classification |
| Wiktor Szyszka | wiktorszyszka.priv@gmail.com | PawelS12/diabetic-retinopathy-ai |
| Paweł Socała | psocala12@gmail.com | PawelS12/diabetic-retinopathy-ai |
| Munna Das | dasmrpmunna93411@gmail.com | dasmrpmunna/Diabetic-Retinopathy-Classification |

All tagged `health` + `diabetes`. Dupe emails (already in DB): Soumil Chugh (soumil.chugh@gmail.com), Anass El Amrany (elamranyanss22@gmail.com), Charwak Dongre (charwakdongre@gmail.com) — all pre-existing from earlier retinopathy/other harvests.

**Next run:** detection p29+, segmentation p19+, classification p16+. Vein approaching exhaustion — expect 3-8 net-new/run; rotate the cron slot soon.

**Minor observations:**
- Empty repos (zero commits yet) surface as `HTTP Error 409: Conflict` on the `get_commits` call — already handled by try/except; it just means a zero-contributor repo, not a rate-limit hit.
- Git author name all-lowercase (`suraj singh`) — title-cased manually on insert to `Suraj Singh`.
- DB schema confirmed: `people.people.id` and `people.emails.id` BOTH have `DEFAULT nextval(...)` — omit `id` in INSERT and use `currval('people.people_id_seq')` for email linkage inside a single BEGIN/COMMIT. The old "no default sequence" pitfall in lead-finding-free-sources is STALE.
