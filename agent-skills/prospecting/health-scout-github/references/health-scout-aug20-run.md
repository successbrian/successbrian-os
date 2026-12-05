# Health Scout — Aug 20 run

Cron run at ~99.9% saturation. Confirmed web search (Reddit/Twitter/forums) still dead — returned only Cleveland Clinic / Mayo Clinic / Wikipedia / R-project. Pivoted to GitHub commit harvesting.

**Method:** 3 passes of the date-qualified fresh-window sweep (`pushed:>2026-08-16`, `>2026-08-18`, `>2026-08-19`) on core terms (glucose/blood-sugar/cgm/semaglutide/diabetes/inflammation/insulin/ozempic/glp1/prediabetes) + remaining page depths (`metabolic+health+data+analysis` p2-4, `nutritional+epidemiology+data` p2-4, `hypertension+data+analysis` p3, `child+mortality+analysis` p3, `obesity+epidemiology+analysis` p2-3, `health+disparity+data+analysis` p2, `clinical+data+science+portfolio` p4, `epidemiology+public+health+data` p3).

**Result: 22 raw → 8 net-new** (14 dupes). ~36% hit rate — better than the residual #11 trough (5.5%), confirming the fresh-window sweep is still the ONLY productive method.

**New leads (DB IDs 241228360–241228367):**
| Name | Email | Repo | Tags |
|------|-------|------|------|
| Jakob Kastelic | kastelic.jakob@gmail.com | js216/glucose | health, blood-sugar |
| Oscar Morillo | oscenrique@hotmail.com | oenriquem/DiabetesRisk-AI | health, diabetes |
| Adarsh Yadav | adarsh.24b01011140@abes.ac.in | adarshyadav001/Glucosense | health, blood-sugar |
| Sanjia Farin | farinsanjia@gmail.com | sanjia00tanaz/diabetes-prediction-ml | health, diabetes |
| Mira Kannan | mirakannan26@gmail.com | mirakannan26/SBI-biovagon (insulin gene BLAST) | health, bioinformatics, diabetes |
| Sameer Advani | sradvani1@gmail.com | Sradvani1/cal-snap (nutrition/weight-loss app) | health, weightloss |
| Rocio Perez Lopez | rociointhecloud@gmail.com | diabetes-risk-and-glp1-eda | health, glp-1, diabetes |
| Sandra Ayi | sandraayi777@gmail.com | sandraayi/informatics-and-data-science-portfolio | health, clinical-data-science |

**Dupes caught (email-before-insert):** Björn Lindh, Osama Abu Hamed, Pavel Aguilar, Gloria David, Karan Shah, Cameron Ingham (×2), Milos Kozak, Yannis Karagiannidis (×2), Roberto Pereira, Pete Schwamb, Anawin Symoukda.

**False positive skipped:** `dipayan1317/SubgridCGMModel` — "SubgridCGM" is astrophysics (circumgalactic medium, Max Planck `mpcdf.mpg.de` domain), NOT continuous glucose monitoring. Added `subgrid`/`circumgalactic`/`cosmology`/`galaxy` to NON_HEALTH keywords.

**Next run:** advance the `pushed:>` window past 2026-08-19. Note `adarsh.24b01011140@abes.ac.in` is an Indian institutional address (ABES Engineering College) — deliverable but flag for MSV/enrichment verification before outreach.

## Aug 20 run #2 (09:20 UTC — same-day follow-up)

Re-swept `pushed:>2026-08-19` (12 core terms) + `>2026-08-18` (12 more terms) + `>2026-08-17` (8 terms) via git-clone (zero core API). **3 net-new** from ~32 search calls:
| Name | Email | Repo | Tags |
|------|-------|------|------|
| Chris Baker | Chris.baker@arrt.org | Delubear/GlucoseTray (44★) | health, blood-sugar |
| William Jacoby | bonelifer@gmail.com | home-health-hub/trividia-truemetrix-ble | health, blood-sugar |
| Jose Costa Teixeira | jose.a.teixeira@gmail.com | hl7-be/glucose-monitoring | health, blood-sugar |

DB IDs 241488449–241488451. All other raw leads (Pete Schwamb, Yannis Karagiannidis, Cameron Ingham, Ben West, Brandon Nielsen, Mira Kannan, Sameer Advani, Jakob Kastelic) were email-dup against existing DB. New pitfall: Replit automation accounts surface on fresh health repos — `users.noreply.replit.com` and names like "Replit Deploy" (added to BAD_EMAILS/BAD_NAMES). `Compound Build`/`Compound Fleet` org-account (iacobpastina@gmail.com) already in DB. **Web search re-confirmed dead** (Reddit/Twitter/forums → only Wikipedia/Cleveland Clinic/hematology.org). Fresh-window is now ~fully dry — next run advance window past 2026-08-20.

## Aug 20 run #3 (11:07 UTC — same-day follow-up)

`pushed:>2026-08-20` returned **0 repos across all 14 date-terms** (window fully dry — same-day qualifier outruns the push index). Fell back to retinopathy page-depth vein (date-independent) which still produces:

- `diabetic+retinopathy+detection` p23-24, `segmentation` p13-14, `classification` p10-11 → 33 repos cloned → **9 net-new, 0 dupes** (100% hit — deepest unmined page depths, no saturation).

**New leads (DB IDs 241518612–241518620):**
| Name | Email | Repo |
|------|-------|------|
| Prashant Sharma | prashaantsharmaa@gmail.com | prashantksharma/diabetic-retinopathy-detection |
| Manhar Sharma | manharsharma007@gmail.com | manharsharma007/diabetic-retinopathy-detection |
| Priyank Soni | priyanksonigeca7@gmail.com | priyanksonis/Automatic-Diabetic-Retinopathy-Detection |
| Sarah Ali | sara2018170167@cis.asu.edu.eg | saraali23/DiabeticRetinopathyFlutterApp |
| Aayush Arora | aayusharora0304@gmail.com | CrimsonRed89/...-Segmentation-Classification-FIVES-DATASET |
| Saumya Prasad | saumyaprasad2004@gmail.com | Saumya-Prasad/...-Segmentation-using-Image-Processing |
| Lauren Bourque | lolobq47@outlook.com | ShriyaGandotra/UNCC_ECE_OPTHOTOOL |
| Charwak Dongre | charwakdongre@gmail.com | charwakDongre/...-Detection-using-a-CNN- |
| Yassine Cherief | fy_cherief@esi.dz | omega-coder/RetinoCheck |

All 9 tags: `health`,`diabetes` (diabetic retinopathy = diabetes complication).

**Next run:** retinopathy detection is the last productive vein — advance to p25-26 (detection), p15-16 (segmentation), p12-13 (classification). Date window: don't bother with `pushed:>` same-day; the date sweep is exhausted. Name normalization note: git author "CHERIEF Yassine" (surname-caps, French/N-African order) → normalized first=Yassine last=Cherief.

## Aug 20 run #4 (13:11 UTC — same-day, 4th run)

`pushed:>2026-08-19` re-sweep (12 terms) mostly dry (0-2 repos/term; `glp-1` = 8 repos but all dupes). Retinopathy page-depth + fresh angles carried the run. **12 net-new / 29 raw (~41% hit)** — 11 email-dupes caught pre-insert, rest consolidated (multi-email people). DB IDs appended after 241518620.

**New leads:**
| Name | Email(s) | Repo | Tags |
|------|----------|------|------|
| Nikos Tsiknakis | tsiknakisn@gmail.com | tsikup/dr-classification | health, diabetes |
| Kushagra Raina | kushagra.raina@gmail.com | krypton08rises/DiabeticRetinopathy_Classification | health, diabetes |
| Denesh Chandrahasan | vdenesh@berkeley.edu | deneshchandra/DR-Medical-Imaging-Project | health, diabetes |
| Jakub Šturc | jakub.sturc@gmail.com | ERNICommunity/DiabeticRetinopathyClassification | health, diabetes |
| Zoltan Czako | czzo@erni.ro | ERNICommunity/DiabeticRetinopathyClassification | health, diabetes |
| Jayanth RG | Jayanthrg007@gmail.com | Thunderclap-ui/Non-Invasive_Glucose_Monitoring_Tool | health, blood-sugar |
| Audrey Renson | audrey.o.renson@gmail.com, arensen@sec01.ll.unc.edu | audreyrenson/addhealthmb | health, inflammation |
| Addison Yam | addisony@bu.edu, addisony@scc2.bu.edu, addisony@scc-wi4.scc.bu.edu | addisonyam/BF550-Chronic-Inflammation-Biomarkers | health, inflammation |
| Rene Coig | rene.coig@gmail.com | rcoig/AD-plasma-inflammation | health, inflammation |
| Jay Pham | vuph79@gmail.com | Retech-Asia/official-signsbeat-homeassistant | health, inflammation |
| Joakim Sørensen | joasoe@proton.me | Retech-Asia/official-signsbeat-homeassistant | health, inflammation |
| Aiyub Ali | aiyubali15-13456@diu.edu.bd | mdaiyub/Diabetes-Prediction | health, diabetes |

**Dupes caught (email-before-insert):** Yannis Karagiannidis (giankar@gmail.com), Saad Serfraz (saad.serfraz@uaf.edu.pk), Satyam Bansal, Rishi Swethan (×2 emails), Ahmed Al Mahrooqi (×2), Hoss Shakiba, Xiaomeng Li, Eugene Huang (eugenehuang1998@gmail.com = YijinHuang repo owner), Flavia Giammarino, Anmol Popli, Rand Muhtaseb.

**New pitfalls:**
- `Md.` honorific (South Asian "Mohammad") NOT in TITLE_PREFIX — `Md. Aiyub Ali` parsed first=`Md.`. Manually normalized to first=`Aiyub` last=`Ali`. Add `md` to title set.
- Non-ASCII names (`Šturc`, `Sørensen`) — PostgreSQL UTF-8 handles fine, keep as-is (don't transliterate).
- 2-char last name `RG` (Jayanth RG) is a valid git author — keep.
- Campus cluster-node emails (`arenson@sec01.ll.unc.edu` = UNC Longleaf, `addisony@scc2.bu.edu` = BU SCC) are deliverable to the same inbox; primary is the gmail/.edu address. Fine to store both.
- **504 Gateway Timeout on deep page searches** (detection p26, segmentation p15-16) — GitHub search API flakes on deep `sort=stars` pages. Retry the failed pages next run; don't treat 504 as "0 repos".
- `pushed:>2026-08-19` re-sweep is now fully dry (all terms duped) — retire the date sweep entirely; it is no longer productive even for fresh-window.

**Next run:** retinopathy detection p27-28 (p25-26 done, p26 504'd — retry), segmentation p15-16 (504'd — retry) then p17-18, classification p14-15 (p12-13 done). Date sweep: SKIP — retired. The retinopathy vein alone remains; expect diminishing 3-8 net-new/run.
