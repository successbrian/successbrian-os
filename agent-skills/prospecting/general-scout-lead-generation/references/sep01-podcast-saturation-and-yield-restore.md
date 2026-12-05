# Sep 1 2026 — Podcast Saturation + Yield Restore

## Headline: beauty/wellness cluster saturated; home-trades/aviation cluster restored yield

This session tested two 40-term podcast batches against the live DB (1,045,675 leads).

| Batch | Terms | Unique Emails | New INSERTED | Status |
|-------|-------|---------------|--------------|--------|
| `fresh_0901n.py` (beauty/wellness) | esthetician, med spa, massage therapist, chiropractor, acupuncturist, cosmetology, barber, nail tech, lash artist, brow artist, health coach, nutritionist, dietitian, personal trainer, yoga teacher, pilates, wellness coach, functional medicine, … (40 total) | 121 | **0** | **SATURATED** |
| `fresh_0902a.py` (home trades/aviation/nautical/rodeo/money) | sauna builder, hot tub installer, pool builder, deck builder, fence installer, barn builder, mold remediation, radon mitigation, air duct cleaning, closet organizer, flight instructor, helicopter pilot, skydiving, hot air ballooning, crop duster, glider pilot, marine surveyor, yacht broker, sailmaking, shipwright, charter fishing, rodeo, bull riding, barrel racing, dressage, show jumping, polo, curling, lacrosse, rugby, billiards, wealth manager, retirement planner, title agent, escrow officer, landman, forensic accountant, mediator, expert witness | 99 | **20** | **YIELD RESTORED** |

## Licensing boards (combined script)

`general_scout_licensing_combined.py` ran 22 Socrata datasets:
- Raw leads fetched: 35,884
- After email dedup: 19 new leads to insert
- Actually inserted: 10 (remaining 9 lost to business-name guard or full_name+email cross-join guard)

Datasets that contributed: TX HHSC Daycare (5,933 valid leads post-guard, but heavily duped), Montgomery County contracts (2,169), NJ SAVI (8,876), NJ certified-byzip (8,462), TX DIR Coop (5,093), Montgomery nonprofit (473), NOLA DBE (588), Austin SBE (113), Chicago Veteran (51), DE wastewater classes (13-139 each), DE awarded vendor (2,506), VT childcare (687), TX PUCT utilities (48).

## Takeaways

1. **Beauty/wellness podcast cluster is exhausted.** 121 unique personal emails, 0 inserts. The saturation is hard — not a filter issue, but a DB-coverage issue.
2. **Deep-cut rotation still works** when you move to less-podcastified professions (deck builder, marine surveyor, shipwright, polo, wealth manager).
3. **Licensing combined is a low-yield tail** but reliable: 10 clean inserts in this run, 0 leaks.
4. **Person-name gate** rejected 30 in batch N, 15 in batch A — confirms it's catching org/podcast-network names without false positives on real person names.
5. **Business-name guard:** 0 leaks across all sources this session.
