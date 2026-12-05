# Cycle 137 — Sep 02 2026 (cron)

**Net-new:** 1 (Yaqzan Ali, `yaqzan_ali@hotmail.com`, Yaqzan/Trader)
**Total options-scout people:** 2,900

## Method
- Time-qualified `pushed:>2026-09-01T00:40:00Z` search (11 angles) → 40 repos in 3 batches
- Batch 1: `options trading`, `covered call`, `wheel strategy` → 29 repos
- Batch 2: `iron condor`, `csp`, `strangle` → 8 repos
- Batch 3: `options dashboard`, `theta strategy`, `put selling` → 11 repos
- Description pre-filter + shallow clone (`--depth 1`) → 7 raw candidates in batch 1, 3 in batch 2, 3 in batch 3
- DB email dedup → 5 already-in-DB, 1 net-new

## Candidates

| Git handle | Email | Repo | Outcome |
|------------|-------|------|---------|
| wangwenda406 | wangwenda406@gmail.com | quant-trading-framework | Already in DB |
| alex66777530 | alex66777530@gmail.com | trading-toolkit | Already in DB |
| Yaqzan Ali | yaqzan_ali@hotmail.com | Trader | **INSERTED** |
| castroarun | arun.castromin@gmail.com | Quantifyd | Already in DB |
| liu xie | lshane1985@gmail.com | options-monitor | Already in DB |
| rramachandran05 | rramachandran05@gmail.com | RL-based-wheel-strategy | Skipped — ambiguous handle, profile `name` is `None` |
| EthanA887 | ethan_a@mail.com | optimize | Skipped — single-token handle, profile `name` is `Ethan` only |
| Sam | sam@samidor.com | futures-levels | Already in DB |
| Sandeep | ambikaputrasandeep@gmail.com | astro-dashboard | Already in DB |
| Sakshar Thakkar | saksharhere@gmail.com | the-iv-league | Already in DB |

## Name Recovery
- **Wang Wenda** — email local-part `wangwenda406` → unambiguous split, title-cased
- **Arun Castromin** — email local-part `arun.castromin` → unambiguous split
- **rramachandran05** — profile `name` is `None`, email local-part is ambiguous (could be `R. Ramachandran` or similar) — skipped
- **EthanA887** — profile `name` is `Ethan` (single token), email local-part is handle-like — skipped

## GitHub Profile API Pitfalls
- `samidor`, `aps-source`, `rramachandran05` all returned HTTP 200 with `name: null` in JSON
- When using `json.load(req)` directly on the urllib response, a `NoneType` error can occur if the code tries to subscript the response object instead of parsing it first
- **Correct pattern:** `with urllib.request.urlopen(url) as req: data = json.load(req)` — then `data.get("name")` safely returns `None` for empty profiles
- Cycle 137 search quota: 10/10 search, 37/60 core

## Insert

```sql
INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES ('Yaqzan','Ali','options-scout',ARRAY['options_trading'],'new');
INSERT INTO people.emails (person_id, email, source) VALUES (286786227, 'yaqzan_ali@hotmail.com', 'options-scout');
UPDATE people.people SET created_date = NOW(), primary_email = 'yaqzan_ali@hotmail.com' WHERE id = 286786227;
```

## Verification
- `people` row: primary_email IS NOT NULL ✓
- `emails` row: source='options-scout' ✓
- `tags` includes options_trading ✓
- `created_date` back-filled to 2026-09-02 02:51:08 ✓

## Blocked domains added
- `cognition.ai` — AI-agent identity (ToolForgeHQ)
- `openclaw.ai` — AI-agent identity
- `spencerstuart.com` — corporate executive-search
- `vitti.capital` — corporate trading firm
- `decay-derby.io` — bot project domain

## Pool saturation
40 fresh repos → 13 raw candidates → 7 after filtering → 5 already in DB → **1 net-new** (2.5% yield).
Same saturation pattern as cycles 134–136.
