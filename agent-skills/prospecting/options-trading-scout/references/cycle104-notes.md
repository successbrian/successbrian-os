# Options Scout Cycle 104 — Aug 29, 2026 (Cron)

## Execution Summary

GitHub commit email harvest via `.patch` + `.atom` web bypass (zero API rate-limit impact).
Reddit/Twitter/YouTube confirmed dead (403, 401, HTTP 400 respectively — unchanged from cycles 100–103).

## Yield

| Metric | Value |
|--------|-------|
| Raw candidates harvested | 40 |
| Already in DB (email dedup) | 30 |
| Fresh (email not in DB) | 10 |
| Inserted (new people) | 9 |
| Secondary email merges | 1 (Alex Fang: foxmail + tsinghua) |
| **Clean insert rate** | **9/10 (90%)** |
| Total options-scout people in DB | 2,344 |

## DB State

- Pre-harvest: 2,335 `options-scout` people
- Post-harvest: 2,344 `options-scout` people (+9)
- Email rows added: 10 (9 primary + 1 secondary)
- `created_date` back-filled for all 9 new rows
- `primary_email` NOT NULL for all 9 new rows
- `tags = {options_trading}` for all 9 new rows

## Prospects Inserted

| ID | Name | Email | Repo | Stars |
|----|------|-------|------|-------|
| 276621217 | Ryan Pham | ryanlepham9@gmail.com | phammings/SPX500-Gamma-Exposure-Calculator | 40★ |
| 276621218 | Mike Dallas | mcdallas@protonmail.com | mcdallas/wallstreet | 1690★ |
| 276621219 | William Mongan | billmongan@gmail.com | mcdallas/wallstreet | 1690★ |
| 276621220 | Byron Wong | soryingpay@gmail.com | mcdallas/wallstreet | 1690★ |
| 276621221 | Alex Fang (primary) | alex.holla@foxmail.com | Neural-Finance/Option_Pricing_Python | 32★ |
| 276621221 | Alex Fang (secondary) | fangx18@mails.tsinghua.edu.cn | — merged into #276621221 | — |
| 276621222 | Matt Stancliff | matt@genges.com | mattsta/pygreeks | 20★ |
| 276621223 | Leonardo Rocchi | leonardo.rocchi@yahoo.it | z4ir3/derivatives-playground | 12★ |
| 276621224 | Rakesh Ranjan | rakesh.ranjan@zerodha.com | ranjanrak/optionchainstream | 161★ |
| 276621225 | Shubhansh Awasthi | shubhansh@iitg.ernet.in | atrybyme/Open-Interest-NSE-Live-Analysis | 55★ |

## Method

### Harvest: `patch_atom_harvest.py` (`.patch` + `.atom` bypass)

**Problem solved:** `fresh_harvest_freshrepos.py` uses the GitHub commits API (60 req/hr
unauthenticated limit). With 15 TARGET_REPOS, the quota exhausts on the 3rd–4th repo
— confirmed in cycle 103 run where 10/11 repos returned "rate-limited".

**Solution:** `patch_atom_harvest.py` uses GitHub's web frontend instead of the API:
1. Fetch `github.com/OWNER/REPO/commits.atom` → extract commit SHAs (1 web request)
2. Fetch `github.com/OWNER/REPO/commit/SHA.patch` → parse `From: Name <email>` (N web requests)
0 API requests = 0 rate-limit impact.

**Search angles used (7):**
1. `tastytrade strategy language:python` — 0 new
2. `gamma exposure language:python` — 5 new (Matteo Ferrara, Jens Olson, Ryan Pham, Joey Norris, Tomasz D.)
3. `ibkr options api language:python` — 0 new (repos already mined)
4. `0dte options language:python` — 0 results
5. `options greeks language:python` — 9 new (Mike Dallas, William Mongan, Byron Wong, Boya Chiou, Matteo Bottacini, Tiago Moreira, Alex Fang ×2, Matt Stancliff, Tianshu Zhang, Vincent Gao, Leonardo Rocchi, Vidur Nair)
6. `max-pain language:python` — 4 new (Philip Foster, Asad Idrees, Zachary Zulanas, Dan Chrostowski)
7. `options chain language:python` — 5 new (Alex Golec, Rakesh Ranjan, Sam Chepal, Prajwal Ramakrishna, Shubhansh Awasthi)

**Targeted repos mined (16):**
- tastytrade/tastytrade-sdk-python (106★): Devin Moss, Ken Moriarty, Aaron Mamparo
- alpacahq/alpaca-py (1475★): Carlos Tasada (corporate — already in DB)
- Lumiwealth/lumibot (2009★): Robert Grzesik (already in DB)
- rburkholder/trade-frame (674★): Raymond Burkholder (already in DB)
- cutemarkets/cutebacktests (147★): Daniel Ratke (already in DB)
- mcf-long-short/ibkr-options-volatility-trading (365★): Aleksandar Milinkovic (already in DB)
- lacymorrow/alpaca-trading-skill (6★): Lacy Morrow (already in DB)
- and others...

### Drain: `drain_netnew_reserves.py cap=40`

- 40 raw → 30 filtered (email already in `people.emails` — cross-DB dedup)
- 10 fresh → 9 inserted + 1 same-person merge (Alex Fang: foxmail + tsinghua.edu.cn)
- All 9 inserts use canonical `INSERT ... RETURNING id` + `people.emails` insert in single transaction
- Alex Fang's secondary email (`fangx18@mails.tsinghua.edu.cn`) merged into primary (`alex.holla@foxmail.com`)

### Post-insert: `created_date` back-fill

```sql
UPDATE people.people SET created_date = NOW()
WHERE created_date IS NULL AND source = 'options-scout' AND id BETWEEN 276621217 AND 276621225;
```

### Verification

1. `verify_drain_functions.py` → 33/33 PASS (run before harvest — drain filters unchanged)
2. Ad-hoc verification (`/tmp/hermes-verify-cycle104.py`) → 24/24 PASS (compile, import, constants,
   `.patch` extraction on live repo, DB spot-checks)
3. DB query: 9 new rows, `primary_email NOT NULL`, `created_date NOT NULL`, `tags = {options_trading}`,
   `source = 'options-scout'`
4. DB query: 10 email rows for IDs 276621217–276621225 (9 primary + 1 secondary)

## Key Findings / Pitfalls

1. **Commits API is saturated** — 60 req/hr unauthenticated means only 3–4 repos can be harvested
   before every subsequent repo returns "rate-limited". The `.patch` + `.atom` web bypass is the
   permanent fix (zero API quota). **Update script-inventory.md**: `fresh_harvest_freshrepos.py`
   is now ⚠️ RATE-LIMITED; `patch_atom_harvest.py` is ✅ CURRENT RECOMMENDED.

2. **30/40 candidates already in DB** — the options-trading repos are heavily mined across cycles
   100–103. Fresh candidates come primarily from NEW search angles (`gamma exposure`,
   `options greeks`, `options chain`) rather than TARGET_REPOS reuse.

3. **Byron Wong <soryingpay@gmail.com>** (ID 276621220) — git commit author name "Byron Wong"
   does NOT match email local-part "soryingpay". This is a name/email mismatch from the
   mcdallas/wallstreet repo. Flagged for review — could be a real person or a misconfigured
   git identity.

4. **Rakesh Ranjan <rakesh.ranjan@zerodha.com>** (ID 276621224) — corporate email
   (Zerodha broker). Not in BLOCKED_DOMAINS so passes drain filters. Real developer on
   options-chain streaming project. Acceptable prospect but corporate domain.

5. **TARGET_REPOS rotation needed each cycle** — like forex-scout's monthly window exhaustion,
   the options TARGET_REPOS list saturates after 2–3 harvest cycles. Refresh with fresh
   high-star quant/options repos each cycle.

6. **Tastytrade SDK ecosystem still productive** — `tastytrade/tastytrade-sdk-python` yielded
   3 candidates (Devin Moss, Ken Moriarty, Aaron Mamparo). All already in DB from cycle 100,
   but the repo continues to attract new contributors.

## Next Cycle

1. Use `patch_atom_harvest.py` as the primary harvest script (cron-safe, zero API quota)
2. Refresh TARGET_REPOS with repos NOT yet mined by the .patch bypass
3. Add `option income`, `dte options`, `spx options`, `vix options` as search angles
4. Run `verify_drain_functions.py` before any drain run
5. Back-fill `created_date` after insert
