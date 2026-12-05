# Forex Scout — Session 2026-08-14 Tier 48 (cron, ~15:36 UTC)

9 prospects inserted. DB IDs: 237030751–237030759. Total forex-scout prospects: 440 (431 prior + 9 new).

## Fresh BARE query terms that yielded NEW repos today (created:>2026-08-13)

Canonical 5 (forex/mt5/metatrader/xauusd/eurusd) + Tier 47 terms (currency/xau/orderflow/price-action/ict) were run FIRST, then a SECOND batch of 10 terms. **The second batch unlocked the most NEW prospects** — `gold`, `scalping`, `smc`, `mql5`, `trading-bot` all surfaced uncataloged individual developers.

**Recommended term rotation for next run (bare single-word):** `gold`, `scalping`, `smc`, `mql5`, `trading-bot`, `forex-signal`, `liquidity`, `gold-ea`. Note: `gold` and `smc` and `liquidity` and `trading-bot` have HIGH false-positive rates (gold = jewelry/theme sites, smc = school homework + "movimentação de chapa grossa", liquidity = DeFi, trading-bot = crypto/stock bots). Filter: keep only repos with forex/gold/XAU/MT5/MQL5 in name or description.

## Prospects (9 NEW)

| Repo | Prospect | Email |
|------|----------|-------|
| R2osters/mt5-bots | Gedeon Compaore | compgede849@gmail.com |
| ThomasChaw/xauusd-propfirm-strategy | Thomas Chaw | tommybcc@outlook.com |
| moadan004/forex-market-data | Mohamed Adan Osman | moadan340@gmail.com |
| JustNotSec/Forex-News-Scrapper-Custom | Muhammad Abdul Malik | justnotsec@gmail.com |
| asifalinissar/GoldSentimentFrontend | Asif Ali Nissar | asifnizar607@gmail.com |
| sathyasarvasuddi/GoldenOps | Sathya Sarvasuddi | sathyasarvasuddi@gmail.com |
| muawiyaabdusaid/Smart-scalping-bot | Muawiya Abdusaid | muawiyaabdusaid@gmail.com |
| benedict860/smc-paper-trader | Benedict Orji | orjibenedict48@gmail.com |
| Phenzic/dokimi-methodology | Julius Ayoola | juliusayoola5@gmail.com |

## Already in DB (deduped, skipped)

- Reza Akhzari (rezaakhzari2018@gmail.com) — id 236911318
- Akshay Ashtekar (akshayashtekar848@gmail.com) — id 236873488
- Sohibjon Xudayberdiyev (xudayberdiyevsohibjon@gmail.com) — id 236873490
- Nouran Alsharawneh (noransharawna@hotmail.com) — id 236947126
- Syed Wajid (syedwajid_9@hotmail.com) — id 236993041 (Tier 47)
- Alex Okoji (alexanderokoji@gmail.com) — id in DB
- Juho Jung (jungjuho@gmail.com) — id in DB
- Moatassim Barakat (moatassimbarakat@gmail.com) — id in DB (Tier 47)

## Dry holes / skipped (new, cataloged for future dedup)

- **Name/email MISMATCH:** `TraderFaisal/SMC` (handle "Faisal" but email inayafarjin@gmail.com), `mccoyzachary0/smcydk` (handle "Zachary McCoy" but email guyaoheng849794@outlook.com = "Gu Yaoheng"), `RayRawat/xauusd-desk` (handle "Ray Rawat" but email meekaer@gmail.com).
- **Single name / no surname:** `surendra2304` (Surendra), `Thato122` (Thato), `vneee123` (Dafin), `ady7ady7` (Adriano), `mhridoy4577` (M Hridoy), `syfractal` (syfractal).
- **Handle/brand/org accounts:** `luckmanorg` (Luckman Org — "Org" suffix), `onlyblackwolf8`, `ixen008`, `webstriker-lab` (Ashwath TT — initials), `MUJEEBADENIJI` (name="REBOOT FRONTEND"), `Tafirenyika-AI` (real name but empty repo, no email), `forexcheatcode`, `PipsNProfit`.
- **Fake/generic emails:** `bankacem` (assistant@example.com), `oluwacoded` (agent@replit.com), `liyueheng340` (codex@local), `sunny-leo922` (esadmin@126.com), `kylin370-gif` (15156264985@163.com phone).
- **Empty clones (no commits):** masadaark, Craig-Pang (name "Craig Pang" but no email), koorepazkasra-dev, tranminhhuu, rezaghasemi800re-cpu, leanhquan, Omriarusi, icotech2019, e0xsecops, hungnt46, Unknown1ss, mofammeremphaki5, Twispra, Lanoualbert1.
- **Student-ID / institutional:** YukaYuu (g2320544@is.ocha.ac.jp — Ochanomizu Univ).

## Name inference patterns (new this session)

- `orjibenedict48@gmail.com` → "Benedict" "Orji" (Nigerian surname-first "Orji" + firstname "Benedict" in email, reversed from Western order).
- `asifnizar607@gmail.com` → "Asif" "Ali Nissar" (git author "Asif ali nissar" — keep "Ali Nissar" together as last name, matches "Ur Rehman" pattern).
- `muawiyaabdusaid@gmail.com` → "Muawiya" "Abdusaid" (Arabic first+last concatenated).
- `juliusayoola5@gmail.com` → "Julius" "Ayoola" (Nigerian first+last; handle "Phenzic" is a nickname, email local-part is authoritative).
- `jungjuho@gmail.com` → "Juho" "Jung" (Korean surname-first in email).
- `sathyasarvasuddi` → "Sathya" "Sarvasuddi" (profile name "SATHYA SAI KUMAR SARVASUDDI" — drop middle "Sai Kumar", first=Sathya last=Sarvasuddi).
- `moadan340` → "Mohamed" "Adan Osman" (profile name "Mohamed Adan Osman", Kenya; keep "Adan Osman" as last name).
- `moatassimbarakat@gmail.com` → "Moatassim" "Barakat" (Arabic).
- `compgede849` → "Gedeon" "Compaore" (git author full name "Gédéon Compaore", normalize é→e).

## DB notes

- `people.people.id` has DEFAULT nextval — plain INSERT works (confirmed, no explicit id needed).
- Batch DO block insert pattern worked cleanly (9/9 inserted, 0 skips).
- Dedup via `lower(email) IN (...)` caught 8 pre-existing prospects before insert.
