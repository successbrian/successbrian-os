---
name: gemini-manual-loop
description: Manual Gemini copy-paste loop — print prompt, ingest answer, never hit API.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gemini Manual Loop

The ONLY Gemini workflow for Altair. There is **NO Gemini API** — the user buys the
web version only. Everything is manual copy-paste between the terminal and
gemini.google.com, with zero API spend.

## The Loop

1. **Print prompt** — Altair prints a clean, copyable question block:
   ```
   python3 /home/successbrian/scripts/gemini_prompt.py "the question to ask Gemini"
   ```
   This prints the question between `----` delimiters so it's obvious what to copy.

2. **User copies** the question into gemini.google.com.

3. **User pastes** Gemini's answer back to Altair.

4. **Ingest** — Altair writes the answer into `altair.second_brain`, flagged
   Gemini-sourced and UNVERIFIED:
   ```
   python3 /home/successbrian/scripts/gemini_ingest.py "PASTED ANSWER TEXT" [--topic some-slug]
   ```
   Row is written with: `category='gemini'`, `source='gemini'`,
   `verification='unverified'`, `confidence='medium'`,
   `expires_at = now() + 90 days`, `tags = ['gemini','unverified','manual-loop']`,
   `session_id='gemini-manual-loop'`. Prints a one-line confirmation with the id.

5. **Background review** — the fact-reverification-loop cron (and downstream
   analysis) picks up rows with `verification='unverified'` and independently
   confirms or rejects them before anything is trusted.

## Scripts

- `/home/successbrian/scripts/gemini_prompt.py` — print the copyable question block.
- `/home/successbrian/scripts/gemini_ingest.py` — ingest the pasted answer into
  `altair.second_brain` flagged `unverified`.

Both connect via `psycopg2` + `~/.pgpass` (host `100.118.53.47`, db
`ecosystem_central`, user `successbrian`), matching `sbos_note.py` style.
See `references/second-brain-schema.md` for the verified `altair.second_brain`
schema and a known-good INSERT.

## Pitfalls

- **NEVER hit the Gemini API.** There is no Gemini API — the user buys the web
  version only, and any API keys that exist are broken. Do not attempt
  `google-generativeai`, HTTP calls to Gemini endpoints, or any key-based call.
  Manual copy-paste only.
- **Gemini has no ecosystem visibility.** It cannot see our DB, agents, or
  hardware. Mark everything `unverified` until independently confirmed — never
  ingest as `verified` or `direct_query`.
- **Verify specific names/numbers before trusting them.** Gemini hallucinates
  about OUR ecosystem (fictional agents, invented prices, wrong specs). Any
  concrete figure (price, RAM spec, timeline, person) must be re-checked against
  the live DB (e.g. `price_check.py`, `inv_builds`) before use.
- **Quote the argv text.** Both scripts take the text as a quoted argv arg, so
  multi-word questions/answers must be wrapped in quotes.
- **Topic is required by schema** — `gemini_ingest.py` falls back to the first
  80 chars of the answer if `--topic` is omitted.
