# Tier 76 — Aug 24, 2026 cron #8 (eighth run same day)

7 net-new prospects inserted (IDs 263535296–263535302) + 1 email enrichment (Anirudha Talmale, 2nd email).
Eighth same-day run after Tier 69 (26), 70 (10), 71 (7), 72 (4), 73 (11), 74 (9), 75 (10).

## Method

- 🔑 **8th-run protocol: widen to a 21-DAY window `created:>2026-08-03`** (Tier 75 mined the Aug 10+ gap;
  the Aug 3–10 gap was still untapped) **and rotate FRESH broker/binary-platform terms siblings hadn't
  touched**: `quotex`/`pocketoption`/`binomo`/`octafx`/`pepperstone`/`dukascopy`/`fxpro`/`avatrade`
  (+ `instaforex`/`xmtrading` planned but search rate-limit hit mid-batch at 10/min).
  8 terms searched → 28 candidates → cloned 20 → 8 clean personal-email candidates → **7 net-new + 1
  enrichment, 2 dupes (~25% overlap).**
- Productive fresh terms: `dukascopy` (BEST — real quant devs with personal-domain emails, gold/XAUUSD
  research pipelines), `pocketoption` (PocketOption API wrappers + trading bots), `quotex` (binary-options
  signal bots, mostly South Asian), `fxpro` (MT5 terminal repos).
- Noise: `avatrade` returned 6 repos but 0 forex-relevant (all filtered — "ava" matches avatar repos);
  `fxpro` matched JavaFX false-positives (`faisalahmed3301/JavaFXProjects`, `ferventuracastcoding/
  1000JavaFXProjects`) — filter "javafx" on sight. `octafx`=0, `binomo`=1, `pepperstone`=1.

## Inserted (name | email | repo)

| Name | Email | Repo |
|------|-------|------|
| Patrick Bergner | mail@patrickbergner.de | patrickbergner/dukasfetch (Dukascopy bulk downloader) |
| Paul Austin | paulaustin3977@gmail.com | Paulaustin3977/gold-daily-strategy (XAU/USD research, n=2654 trades) |
| Otavio Morais | otavio.hfm36@gmail.com | otaviomorais/pocket-sniper (PocketOption MTProto auto-trader) |
| Sifat Mia | sifatmia14523@gmail.com | sifatmia14523-beep/Quotex-ai-bot- |
| Roman Axel | romanaxel0089@gmail.com | roman786787/quotex-single-bot |
| Anas Bilal | quotexaa17@gmail.com | anas708bilal/anas (quotex trading bot) |
| Isidore Echefula | echefula4@gmail.com | isdore95/PocketOption_AI_IndicatoR |

Enrichment: `Anirudha Talmale` (existing pid 238332344) — added `anirudhatalmale6@gmail.com` (now has 6/7/9).

## Dupes caught this cycle (email LOWER-index pre-check)

James Sawyer (james@jamessawyer.co.uk), Noa Josic (noa.josic@gmail.com, Tier 56 win).

## Name-inference patterns (durable)

- **Handle gives first name + email local-part gives surname** → combine: `isdore95`+`echefula4@` →
  "Isidore Echefula" (Igbo Christian given + Igbo surname). Distinct from the name/email MISMATCH skip —
  here the two halves form a COHERENT full name.
- `sifatmia14523` (handle+email identical) → "Sifat Mia" (Bangladeshi; "Mia" is a Bengali honorific surname).
- `romanaxel0089@` → "Roman Axel" (concatenated first+last in email local-part, handle "roman786787" only
  gives first name).
- `otavio.hfm36@` + handle `otaviomorais` → "Otavio Morais" (handle is unambiguous, email local-part
  `otavio.hfm` = first + initials).

## Skips this cycle

- Brand/org accounts: `selphaware` (Users API name="Selphaware", no individual), `ericksmith7071-hash`
  (git "onspace.ai" <onspace.ai@gmail.com>).
- Ambiguous/no-name: `1marson` (git name handle, two emails marson9248@ + zandan53.alex@), `usmanch96`
  (Users API name="M Usman" single name, noreply-only commits), `vudo805` (github-actions[bot] only),
  `Tharuka2003` (single name "Tharuka"), `abuabakartufail` (handle "Tufail" vs email "imbakarjutt" Jutt —
  MISMATCH), `premlatha8143` ("Premalatha" = single female name, no true surname).
- Empty clone: `shakilahmedvipid90-star/quotex-telegram-bot`.

## Rotation-map updates

- ADD productive: `dukascopy`, `pocketoption`, `quotex` (binary-options/FX-adjacent veins, high on wide windows).
- ADD noise: `avatrade` (avatar false-positives), `fxpro` (JavaFX false-positives), `instaforex`/`xmtrading`
  (untested — rate-limited).
- Note: search rate-limit (10/min) hit after 8 terms; batch searches ≤8 terms/min.
