# Cycle 139 — Sep 02 2026 (cron)

**Net-new:** 5 (4 auto + 1 manual recovery).
**Total options-scout people:** 2,909 → 2,914.

## Method
- Window `pushed:>2026-09-02T04:30:00Z` (past cycle 138's ~04:39 UTC last-insert), 19 angles, sort=updated.
- 108 fresh repos → 51 raw candidates → shallow clone (`--depth 1`) + owner-login profile recovery.
- `drain_netnew_reserves.py` → `fresh=17 inserting=4`.

## Clean inserts (5)
| id | Name | Email | Repo | Relevance |
|----|------|-------|------|-----------|
| 287035749 | Sipho Chipanga | sichijhb025@student.wethinkcode.co.za | Sipho-chi1/Gypsi-Trading-Agent | Trading agent (student email — WeThinkCode SA) |
| 287035750 | Juan Manuel Sanchez | jmsanchezfer05@gmail.com | Juanma0522/quantitative-options-pricing | Quantitative options pricing |
| 287035751 | Carlos Novo | carlos.novo@edu.uah.es | carlos-novo/TFG_Opciones | TFG (final-year project) on options pricing |
| 287035752 | Gleb Matrunich | gleb@matrunich.com | gmatrunich/nautilus-alpaca | Nautilus+Alpaca trading integration |
| 287035909 | Steve Shan | qiduoshan222@gmail.com | SteveShan222/Monte-Carlo-Option-Pricing-Engine | MC option pricing (manual camelCase git-name recovery) |

## Learnings

1. **Cycle-138 bug fix VERIFIED but the `looks_like_handle` gate was over-restrictive.** The fix
   (query the REPO OWNER login for profile name, never the git author name) was applied — but the
   added `looks_like_handle()` gate (return True only on digits or vowel-less names) blocked
   owner-profile lookups for vowel-containing handles (`alvaarocl`, `jeanfiani`, `dada63924`).
   Net effect was harmless THIS cycle because those were all already-in-DB
   (`alvarocarpintero2@gmail.com` → "Alvaro Carpintero", `jeanfiani@gmail.com` → "Jean Fiani"
   already present from prior cycles). **Proper fix:** for single-token git names, ALWAYS query the
   owner login (it is a valid GitHub username by construction — no wrong-person risk), do NOT gate
   on vowel/heuristic `looks_like_handle`.

2. **GitHub `/users/{login}` SECONDARY rate limit — primary count lies.** After the harvest's ~8
   owner lookups, `GET /users/{login}` returned 403 "rate limit exceeded" for ALL 7 follow-up
   lookups, even though `rate_limit` showed `core 52/60 remaining`. Unauthenticated user-endpoint
   secondary limits (~10-20/hr/IP) kick in far below the advertised 60/hr. Confirms the existing
   skill rule: **do NOT retry `/users` on 403; fall straight to email local-part recovery.** The
   `rate_limit` endpoint's `core.remaining` does NOT reflect the secondary user-endpoint throttle.

3. **camelCase git-name split is still the highest-yield manual recovery.** `SteveShan222` →
   "Steve Shan"; surname "Shan" independently corroborated by email local-part `qiduoshan222`.
   Same class as cycle 122's `wangwenda406`→"Wang Wenda". Split on the camelCase boundary, drop the
   trailing digit suffix, and require the surname token to also appear in the email local-part
   (defense against fabrication).

4. **Prior-cycle bad-name rows surfaced (data quality, not this cycle):** `Taha MM`
   (fadilrezokt@gmail.com, tfrmma/options-pricing-engine-rs) — last_name is the initials "MM";
   `Victor He` (victorheweinan725@yahoo.com.sg) — last_name truncated to "He" (full pinyin
   "He Weinan"). Both are real prospects (not false positives); do NOT flag `status='bad'`, but
   note surnames are incomplete. Can't resolve without `/users` API (secondary-limited).

## Pool saturation (unchanged)
108 fresh repos → 51 raw → 17 fresh emails → 5 net-new (29% of fresh). Same single-digit yield as
cycles 134–138. Bots (`github-actions[bot]`, `dependabot[bot]`, `renovate[bot]`) and
`users.noreply.github.com` identities continue to dominate the fresh-pushed pool.
