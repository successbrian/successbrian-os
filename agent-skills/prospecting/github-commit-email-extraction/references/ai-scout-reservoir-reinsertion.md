# AI Scout — Reservoir Re-Insertion (Zero-Clone Rounds)

Round 74 (Aug 25, 2026) established the reservoir re-insertion pattern for the saturated AI niche. After 73 rounds + full contributor sweeps, the cheapest path to net-new contacts is NOT re-cloning — it is re-inserting quality picks from the `/tmp` net-new JSON reservoir left over from prior full sweeps.

## Why re-insert instead of re-clone

- Full sweeps (`git clone --filter=blob:none --no-checkout`) harvest EVERY author once. The net-new sets (already email-deduped against `people.emails`) persist in `/tmp/*.json`.
- Later rounds did NOT drain them: Round 74 email-dedup found **5,363 net-new candidates** still available, only 36 of 5,399 quality candidates already in DB (despite 12,979 total ai-scout people).
- Re-inserting costs zero clone time and zero API rate-limit. It is the correct first move for any mature niche.

## Reservoir file schema map (5 files, 3 formats)

| File | Approx len | Schema |
|------|-----------|--------|
| `/tmp/ai73_fresh_netnew.json` | 1199 | `{first,last,email,repo}` |
| `/tmp/ai73_netnew.json` | 3954 | `{first,last,email,repo}` |
| `/tmp/ai_net_new.json` | 2633 | `{first,last,email,repo,score}` |
| `/tmp/ai_adj_netnew.json` | 1415 | `{name,email}` (full name in `name`) |
| `/tmp/net_new.json` | 976 | `{first,last,email,domain,score,repo}` |

Normalize the `name`-only format via `name.split()` (first token = first, remainder = last). Dedup by lower(email) across ALL files first, then chunk-query `people.emails` (lower(email) IN (...), 500 per chunk) for existing rows.

## Re-insert workflow

1. Load all reservoir files; normalize to `{first,last,email,repo}`.
2. Quality-filter: valid first+last (2+ chars, capitalized, no handles/shell chars), reject junk email domains (noreply/github/qq/163/local/example/etc).
3. Email-dedup vs `people.emails` (chunked IN of 500).
4. **Name-collision pre-check** — `(lower(first),lower(last)) IN (...)` on `people.people` (indexed, fast) BEFORE inserting, for every distinctive candidate.
5. Insert via the Step 5 DO block (nextval + primary_email + extra_data repo), tagging `ai`, `prompt-engineering`.

## Key lesson: email-dedup alone misses name-collisions

The email-dedup step (step 3) only catches the SAME email. It does NOT catch the same PERSON under a different email. Round 74 confirmed three "net-new" candidates were already in DB under work emails:

- Jay Alammar — reservoir `alammar@gmail.com` vs DB `jay.alammar@cohere.ai` (id 224856256)
- Joao Gante — reservoir `joaofranciscocardosogante@gmail.com` vs DB `joao@huggingface.co` (id 238392495)
- Abubakar Abid — reservoir `aaabid93@gmail.com` vs DB rows `islamrealm@gmail.com` (236855865) + `abubakar@huggingface.co` (237053881)

Always run the name pre-check (step 4). For distinctive names it is safe to consolidate (attach the new personal email to the existing ai-scout row); for ambiguous names, insert as new.

## FEC-donor name collisions (do NOT consolidate)

Name matches against `fec_donor_*` / `msv_relative` / `migrated_*` rows are DIFFERENT people (political donors, relatives) who happen to share a name with an AI researcher. Examples re-confirmed Round 74: "Robert Caulk", "Tim Baumgartner", "Scott Lundberg", "Emre Kiciman". Insert the AI researcher as a NEW ai-scout row; never attach their email to a fec_donor/migrated record.

## Round 74 contacts (IDs 265233564–265233573)

Niklas Muennighoff (n.muennighoff@gmail.com), Remi Louf (remilouf@gmail.com, outlines creator), Pasquale Minervini (p.minervini@gmail.com), Ofer Mendelevitch (ofermend@gmail.com), Eldar Kurtic (eldarkurtic314@gmail.com), Duygu Altinok (duygu.altinok12@gmail.com), Karen Javadyan (kajarenc@gmail.com), Jennifer Cwagenberg (candiedcode@gmail.com), Zafir Stojanovski (zafir.stojanovski@icloud.com), Matthias Dittrich (matthi.d@gmail.com).
