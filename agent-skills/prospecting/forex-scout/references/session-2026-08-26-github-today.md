# Session 2026-08-26 — GitHub Today-Window Run (Tier 89)

**Date:** Aug 26, 2026 (~15:00 UTC)
**Window:** `created:>2026-08-25` (today-only, YESTERDAY as threshold)
**Result:** 16 net-new prospects (IDs 269677276–269677292), 3 sibling dupes caught by email pre-check.

## Sources Attempted

| Source | Outcome |
|--------|---------|
| Reddit r/Forex | ❌ HTTP 403 (Cloudflare) |
| Twitter/X | ❌ HTTP 301 login-wall redirect |
| YouTube Data API v3 | ❌ `400 API_KEY_INVALID` (key `AIzaSy...OdE4` expired/IP-restricted) |
| YouTube HTML scrape (browser) | ⚠️ Viable but contact-form-gated — Andrew Mitchem's email already in DB. Coach Mike's site returned no public emails via curl. |
| GitHub bare-term search | ✅ Primary source — 16 prospects |

## GitHub Search → Clone → Email Extraction

### Search terms run (2 batches)
- **Batch 1 (today only `created:>2026-08-25`):** `forex` (50 repos), `mt5` (17), `xauusd` (18), `scalper` (12), `mql5` (9), `metatrader` (7), `smc` (24), `xau` (25), `gold` (200), `trading-bot` (0), `forex-trading` (0), `prop-challenge` (0), `carry-trade` (0)
- **Batch 2 (range `created:2026-08-24..2026-08-25`):** broad `forex` search → 110 repos → 23 cloned

### Total clones attempted: ~45 repos (depth 5)
### Emails extracted: ~25 clean personal emails
### Net-new after DB dedup: 16

## Key Findings

### 1. Today-window still productive despite sibling saturation
Even at ~15:00 UTC on Aug 26, the canonical bare terms (`forex`/`mt5`/`xauusd`/`mql5`/`metatrader`/`smc`/`xau`) all still returned 5-50 fresh repos on the today-only window. Sibling overlap was ~50% (3 of 17 candidates already inserted by concurrent forex-scout runs within hours) — email-dedup pre-check is the only reliable gate.

### 2. `*-cmd` author handles
`vicqigemini-cmd/bot-ae` → `vicqigemini@gmail.com`. The `-cmd` suffix is a GitHub Copilot coding agent username, but the commit email is a real personal gmail. Do NOT skip these repos — verify the commit email is personal before discarding.

### 3. Chinese spam farms on `xau` term
- `xaunjt` (username `thompsonstepphanie6088`) — repo contains Chinese luxury-goods adverts ("万泰娱乐主管丨奢侈品"), not forex. Email `michellecontreras3475@outlook.com` is a burner mismatch. **SKIPPED.**
- `xaupzr` (username `eddiejeroenmat`) — identical spam pattern. **SKIPPED.**
- These are NOT forex repos despite matching `xau` / `xauusd` terms.

### 4. Indonesian triple-name email splitting
`cahyaagengoktavian@gmail.com` → Git author "Cahya Agen" (handle-derived). The email local-part `cahyaagengoktavian` is a 3-part Indonesian name (Cahya Ageng Oktavian), but Git config only produced 2 tokens. Inserted as "Cahya Agen" with note that full name is "Cahya Ageng Oktavian". Consider Users API lookup for future cases.

### 5. YouTube educators are contact-form-gated
Forex coaching channels (Andrew Mitchem = The Forex Trading Coach, Coach Mike) have website links but emails are behind contact forms, not in HTML. Only video-description embedded emails are scrapeable — and those were already in the DB.

## Prospects Inserted

| ID | First | Last | Email | Source Repo | Notes |
|----|-------|------|-------|-------------|-------|
| 269677276 | Viqi | Gemini | vicqigemini@gmail.com | bot-ae | MT5 Expert Advisor, `-cmd` handle |
| 269677277 | Dra | Allan | draallan0@gmail.com | dra-allan | MQL5/AI automation |
| 269677278 | Rangga | Pratama | hyper4471@gmail.com | MT5BOT | Indonesian MT5 bot |
| 269677279 | Cahya | Agen | cahyaagengoktavian@gmail.com | scalper | Indonesian, triple-name |
| 269677280 | Akshat | Jain | j.akshat80766@gmail.com | Scalper | Infinn broker API scalper |
| 269677282 | Damson | Ihirwe | ihirwedamson@gmail.com | smc_bot | SMC bot |
| 269677283 | Galih | Mario | galmario63@gmail.com | xauusd | XAUUSD trader |
| 269677284 | Bby | Lion | codelab042@gmail.com | XAUUSD_shill | Next.js XAUUSD app |
| 269677285 | Jonas | Atakay | jonasatakay234@gmail.com | Black-Coded-Fx | Trading academy |
| 269677286 | Dawit | Sema | dawitsema520@gmail.com | forex-ai | Multi-asset AI |
| 269677287 | Enzo | Potier | enzo.potier@etudiant.univ-reims.fr | ForeXalt | French student |
| 269677288 | Haider | Nisar | haidernisar83@gmail.com | forex-bot | Pakistan |
| 269677289 | Modibbo | Ali | salihchindo@gmail.com | ForexMind | Reinforcement-learning forex env |
| 269677290 | Conshens | Gituku | conshensgituku07@gmail.com | fxpesa-h1-signals | Kenya H1 signals |
| 269677291 | Benjamin | Boyer | bzign.crea@gmail.com | jimbot | Multi-asset analysis engine |
| 269677292 | Dom | Hallas | dom87hallas@gmail.com | microlens-dashboard | UK trader |

### Sibling dupes caught (not re-inserted)
- Rumesh Chathuranga — `rumarumesh1220@gmail.com` (ID 269346202, already in DB)
- Wellington Mahohoma — `wellingtontmahohoma@gmail.com` (ID 266799666, already in DB)
- Pritam Roy — `pritamroy13052003@gmail.com` (ID 266799662, already in DB)

### Skipped / rejected
- `ciklez/smc` — empty template HTML site, handle-only git name → marked `status='skipped'` (FK on tasks prevents DELETE, used UPDATE-in-place per skill pitfall)
- `xaunjt` / `xaupzr` — Chinese spam farms with fake emails
- `veevol/mt5` — MQL5.com noreply + handle-only
- `xauusd_erwin` / `xauusd_galmario` — empty clones (no commit emails)

## Next Run Guidance

**Untapped window:** `created:>2026-08-26` (tomorrow's window) + range query `created:2026-02-01..2026-02-28` — Tier 88 flagged Feb+earlier as "still un-mined."

Productive terms for next cycle (based on this run's results): `forex`, `mt5`, `xauusd`, `mql5`, `metatrader`, `smc`, `xau`, `gold`, `scalper`, `trading-bot` (canonical re-runs still net-new on today-window).

**Process improvement:** The enrichment pipeline auto-elevated 15 of 16 new records to `enriched` status within minutes of insertion — verifying by `status='new'` is no longer reliable; use the `verification query` in SKILL.md (email-based JOIN).
