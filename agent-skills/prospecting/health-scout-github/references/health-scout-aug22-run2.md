# Health Scout — Aug 22 run #2 (retinopathy page-depth vein, continued)

~100% saturated niche. Web search (Reddit/Twitter/health forums) still dead — skipped per skill doctrine. Retinopathy page-depth is the only productive vein. Segmentation dropped entirely (3 consecutive runs = 0 leads). Dropped `diabetic+retinopathy+segmentation` from PAGE_DEPTH_TOPICS and expanded detection/classification to fill the freed API budget.

**Depths mined:** `diabetic+retinopathy+detection` p50-54, `classification` p37-41. sort=stars, per_page=8, 4 repos/page. 48 API calls (added `time.sleep(3)` between page search calls to stay under the 10 req/min search rate limit).

**Result: 10 raw → 9 net-new** (1 dupe: Priyanshi Jaiswal — priyanshijaiswal20@gmail.com already in DB, caught by email pre-query). 9 people + 9 emails inserted. DB IDs 250722556–250722564.

| Name | Email | Repo |
|------|-------|------|
| Dmytro Fishman | dmytrofishman@gmail.com | skyfallen/Kaggle-Diabetic-Retinopathy-Detection (1★) |
| Arslan Hafeez | arslanhafeez1211@gmail.com | m-arslan-hafeez/Diabetic-Retinopathy-Detection-App (1★) |
| Aditya Oke | okeaditya315@gmail.com | oke-aditya/robust_retinopathy (1★) |
| Mainul Islam | mainulislam79@gmail.com | mainuliitkgp/Diabetic-Retinopathy (1★) |
| Snehitha Yella | 22eg112e10@anurag.edu.in | Snehithayella/diabetic-retinopathy-classification (0★) |
| Ankit Dubey | ankitdubeys007@gmail.com | Ankit1dubey2/Diabetic-Retinopathy-Classification (0★) |
| Shreyas HS | shreyashs5757@gmail.com | bhavanadm147/Diabetic-Retinopathy-Classification (0★) |
| Yohana Elisa Marpaung | yohanaelisamarpaung@gmail.com | yohana-elisa-marpaung/diabetic-retinopathy-classification (0★) |
| Youssef Belyazid | belyazidyous@gmail.com | bjosep/Diabetic_Retinopathy_Classification (0★) |

All tagged `health` + `diabetes`.

**Name cleanup applied:** `M. Arslan Hafeez` → dropped the `M.` initial (first=Arslan, last=Hafeez). `SK MAINUL ISLAM` → dropped the `SK` (Sheikh) honorific + title-cased (first=Mainul, last=Islam). Note: `M.` (initial) is NOT caught by the title-prefix check (which only strips `dr/mr/mrs/ms/prof/md`) — an initial like `M.` still passes through as a first name. Consider adding single-letter-with-period to the name filter next run.

**Next run:** detection p55+, classification p42+. Both veins still yielding (~9 net-new / 10 pages combined). Segmentation permanently dead. Cumulative ~1101 people / ~1084 emails.
