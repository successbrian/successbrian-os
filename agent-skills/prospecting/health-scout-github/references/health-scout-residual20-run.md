# Health Scout — Residual #20 Run (Aug 17, 2026)

**Summary:** 29 net-new people / 29 emails → 728 people / 679 emails cumulative (was 699 / 650).

## Method
`health_gitclone_sweep.py` (zero core-API git-clone sweep), DATE_QUAL advanced to `pushed:>2026-08-16`:
- **Date-qualified topics** (12): `continuous+glucose+monitor`, `glucose+tracker`, `diabetes+tracker`, `cgm+app`, `insulin+pump`, `blood+sugar+monitor`, `glucometer+app`, `inflammation+tracker`, `insulin+resistance+tracker`, `prediabetes+tracker`, `metabolic+health+tracker`, `diabetic+retinopathy+detection` — several returned 0 repos (window ~dry).
- **Page-depth** (retinopathy, still the richest date-independent vein): `diabetic+retinopathy+detection` p21-22, `segmentation` p11-12, `classification` p8-9, plus `continuous+glucose+monitor` p6-7.
- **Fresh angles**: `retinal+image+diabetes+classification`, `fundus+image+classification`, `diabetic+retinopathy+grading`, `glucose+monitor+machine+learning`, `chronic+inflammation+analysis`, `insulin+resistance+prediction`.

95 repos cloned, 45 raw leads, 29 net-new after email dedup (16 dupes: Steven Trawley, Flavia Giammarino, Rishi Swethan ×2 emails, Yijin/Eugene Huang same email, Ramzi/Khalil/Ben IDRiD-challenge multi-email overlaps, Anmol Popli, Ahmed Al Mahrooqi ×2 emails, Rand Muhtaseb, Josh/Mikael HL7/cgm, Keita Okano, Md Imran Hasan).

## Net-New Leads (29 people / 29 emails, IDs 237836690–237836718)

Highlights by tag:
- **blood-sugar / CGM (12):** Josh Mandel (jmandel@alum.mit.edu, HL7/cgm), Mikael Rinnetmäki (mikael@sensotrend.com), Ran Cui (ran.cui@hotmail.com), Vishnu Sashank Dorbala, Rodrigo Perez-Vicente (×2 emails), Mathew Vincent, Milan Dean, Dimitrios Psaltos (berkeley.edu), Junho Kim, Jacob Bender, Jakub Dylag.
- **diabetes / retinopathy (16):** Lata Saha, Aswin Visva, Yash Ankush, Farrell Astrada, Sai charan Veshala, Maryam Mahmoud, Anass El Amrany, Mohaimenul Azam Khan Raiaan, Shidqie Taufiqurrahman, Zahra Esparghami, Muhammed Sinan, Xiaomeng Li (CANet 84★), Khalil Ouardini (×2 emails), Ben Maheu, Michele Bernardini (type-2 diabetes risk).
- **inflammation (1):** Kurt Hausman (Cytokine-Connectivity).

## Saturation Update
- `pushed:>2026-08-16` window was ~dry on CGM/tracker terms (many 0-repo returns) — the fresh-repo date sweep is thinning.
- **Diabetic-retinopathy page-depth remains the single richest live vein** (p21-22 detection, p11-12 segmentation, p8-9 classification all produced). Detection still has 3,188 total repos.
- **Recommendation:** next run push retinopathy detection p23+, segmentation p13+, classification p10+, and try fresh micro-angles (`retinal+vessel+segmentation`, `glaucoma+detection`, `retinopathy+grading+deep+learning`, `fundus+image+analysis`).

## Operational Notes
- Bug caught in ad-hoc insert helper: `RETURNING id` via `psql -t -A` returns `id\nINSERT 0 1` — must take the FIRST line, not parse the whole string. The person rows inserted fine (699→728) but email pairing initially failed; fixed by reconstructing exact insert order (IDs are sequential) and pairing emails by ordinal. **Durable writeup: `references/db-insert-pitfalls.md`.**
- Dedup by email (not name) as always — name query times out on 210M-row table.
- `people.people.id` has proper `nextval` DEFAULT; `RETURNING id` works when parsed correctly.
