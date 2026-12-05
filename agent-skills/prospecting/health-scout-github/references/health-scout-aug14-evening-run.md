# Health Scout — Aug 14 evening run (4th run of day)

Net-new: **22 people / 24 emails** (cumulative 666 people / 604 emails). DB IDs 237171313–237171334.

## Method

Two git-clone harvests (zero core-API usage; search API only):
1. **Date-qualified sweep** `pushed:>2026-08-14` across 14 terms → **0 repos** (window advanced too
   far — nothing pushed after midnight UTC yet). Date sweep is temporarily dry.
2. **Retinopathy page-depth** (date-independent, `sort=stars`) + 3 fresh retinal-imaging angles → **22 net-new**:
   - `diabetic+retinopathy+detection` p12-16
   - `diabetic+retinopathy+segmentation` p4-6
   - `diabetic+retinopathy+classification` p2-3
   - fresh angles: `retinal+image+diabetes`, `fundus+image+classification`, `diabetic+retinopathy+grading`

## Net-new leads (22 people / 24 emails)

| First | Last | Email(s) | Repo |
|-------|------|----------|------|
| Aaditya | Gupta | aadityavidit@gmail.com | aadityaguptaaa/diabetic-retinopathy-detection |
| Anmol | Popli | anmol.ap020@gmail.com | apopli/dr-detection |
| Yaqi | Wang | wangyaqicv@gmail.com | YaqiWangCV/LKD |
| Petr | Stádník | peta.stadnik@email.cz | PetrStadnik/idrid_segmentation |
| Geevarghese | George | thatgeeman@gmail.com | thatgeeman/retinopathy_classification_resnet18 |
| Hrant | Khachatrian | hrant@egern.net | YerevaNN/Kaggle-diabetic-retinopathy-detection |
| Pratham | Nawal | pratham.nawal21@gmail.com | PrathamNawal/Diabetic-Retinopathy-Detection |
| Saurav | Kumar Bakuli | saurav.bakuli777@gmail.com | saurav6422/Diabetic-Retinopathy-Detection-System |
| Tian | Lan | tianlan2007@gmail.com | lantian2012/CS205_Project |
| Sanidhya | Vijay | sanidhyavijay53@gmail.com | TroyLightspeed22/gomodiarect |
| Angel | Egwaoje | egwaojeangel@gmail.com | egwaojeangel/retinalens-ai-diabetic-retinopathy-detection |
| Michael | Liu | liumichaeler@gmail.com + m529liu@watgpu.cs.uwaterloo.ca | jessicayuan1/fundus-image-segmentation |
| SM | Mazharul Islam | mazharul2752@gmail.com | smmislam/dr-vessel-segmentation |
| John | Jenkinson | john.jenkinson@utsa.edu | johnjenkinson/diabetic-retinopathy-classification |
| Prajwal | Pokhrel | prajwal.pokhrel18@gmail.com | lixiangcog/diabetic-retinopathy-web-app |
| Soumil | Chugh | soumil.chugh@gmail.com | soumilchugh/Diabetic-Retinopathy |
| Taofik | Ahmed Suleiman | suleimantaofik6@gmail.com | suleimantaofik6/Hard-Exudate-Segmentation |
| Hoss | Shakiba | hossshakiba@outlook.com | hossshakiba/EyeSee |
| Szymon | Nakoneczny | szymon.nakoneczny@gmail.com | snakoneczny/diabetic-retinopathy |
| Ahmed | Al Mahrooqi | ahmed1996said@gmail.com + ahmed.almahrooqi@hyperganic.com | ahmed1996said/gardnet |
| Rand | Muhtaseb | remuhtaseb@gmail.com | ahmed1996said/gardnet |
| Yijin | Huang | eugenehuang1998@gmail.com | YijinHuang/Lesion-based-Contrastive-Learning |

## Dupes caught (1 person / 2 emails)
- Rishi Swethan (rishiswethan.c.r@gmail.com + rishiswethan.s.c.r@gmail.com) — already in DB from residual #14/#16.

## Saturation updates

- **Date-qualified `pushed:>2026-08-14`** — 0 repos for all 14 terms. Window advanced too far. Next run use `>2026-08-15`.
- **Retinopathy detection** p12-16 mined (still yielding). Push p17+.
- **Retinopathy segmentation** p4-6 mined. Push p7+.
- **Retinopathy classification** p2-3 mined. Push p4+.

## Pitfalls / notes
- `pushed:>2026-08-14` (raw `>` and `%3E` both) returns 0 — the date window has outrun the push
  index. The date-qualified sweep is only productive when there IS new push activity since the last
  window. Fall back to date-independent page-depth scans when the window is dry.
- Git author name-order reversal still appears (Yijin Huang ↔ Eugene Huang share eugenehuang1998@gmail.com;
  same person, YijinHuang repo owner). Dedup by email collapses correctly.
- Big dataset repos (gardnet 16★, DDR-dataset 130★) yield MULTIPLE individual contributors — harvest all
  commit authors, not just the first (Ahmed Al Mahrooqi + Rand Muhtaseb both on gardnet).
