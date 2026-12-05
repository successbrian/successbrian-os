# Reading AnythingLLM Documents (Altair Deep-Digest)

The READ side of the AnythingLLM corpus at `/home/successbrian/anything-llm/storage/documents/`, for the overnight digest cron. The WRITE/ingestion side is in `anythingllm-direct-ingestion.md`.

## Directory layout

```
storage/documents/
├── successbrian-ecosystem/            # small curated set (SOUL, AGENTS, USER, TOOLS, manifest)
├── oliabo-campaign/                   # README + migration-plan
├── mavity-ecosystem-operations-manual.md   # raw markdown, no wrapper
└── custom-documents/                  # ~60K files — the bulk, heavily duplicated
```

## Two storage forms (handle BOTH)

1. **JSON wrapper** — `<basename>.<ext>-<uuid>.json`, e.g.
   `00_ECOSYSTEM_BIBLE.md-8df972c3-eb65-4808-b31a-efe730966ca3.json`.
   Content lives in the `pageContent` field (fallback `.content`).

2. **Raw markdown** — no `.json` suffix, no uuid, e.g.
   `Brian_Canonical_ContactFlowCRM_Email.md`, `mavity-ecosystem-operations-manual.md`.
   The file IS the content. `jq` on it throws `JSONDecodeError` — treat that as
   "read the file directly", not as corruption.

## Dedup: many JSONs per logical doc

The re-ingestion loop writes duplicate JSONs for the same doc under different
uuids. To find UNIQUE documents, strip the uuid suffix and `sort -u`:

```bash
cd .../custom-documents
ls -1 | sed -E 's/-[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\.json$//' | sort -u
```

~1,900 unique docs vs ~60K JSON files (~3% unique). Always operate on the unique
basename list, never on raw `ls`. To pick one copy of a dup set, `grep -iE "^BASENAME" | head -1`.

## Extract one doc's content

```bash
f=$(ls -1 | grep -iE "^BASENAME" | head -1)
jq -r '.pageContent // .content // empty' "$f"   # JSON form
# if that returns nothing or throws, the file is raw markdown: cat "$f"
```

`raw-*` prefix convention: `raw-<agent>-<doc>` = ingested raw from an agent's
outbox/order output (e.g. `raw-meghan-assist-1_02_cfcrm_pricing_tiers`); clean
`NN_NAME.md` names = authored docs. `raw-` files often carry a leading
`Source: <path>` line inside `pageContent`.

## Re-ingestion loop (recurring concern)

The collector re-ingests the same docs repeatedly with no dedup guard. File count
climbs ~11K/3 days (49,609 Aug 17 → 60,262 Aug 18). BUT the whole
`custom-documents/` dir is only ~281MB — so the disk bloat from this loop is SMALL.
If disk is filling fast, look elsewhere first — the loop is NOT the disk problem
(`custom-documents/` stays ~300–400MB even at 80K+ files). Confirmed culprits (Aug 25):
- `anything-llm/storage/lancedb` — vector store grows unbounded (**149GB** and climbing). First suspect on any disk triage; needs compaction/prune, not blame on the loop.
- `~/options_scout_cycle*` dirs — options-trading-scout writes a multi-GB artifact per run and never cleans up (**~34GB** across cycle54/60/64/69/72). Needs a retention cap on the cron.
- `~/meghan-q6.gguf` = 22GB (known, often unpruned).

Triage with: `du -sh ~/anything-llm/storage/lancedb ~/options_scout_cycle* ~/meghan-q6.gguf` and `du -sh ~/* | sort -rh | head -12`. The real cost of the loop
is index noise + orphan churn, not disk pressure.

**The loop can switch modes (append → overwrite-in-place).** As of Aug 20 it went
from minting ~8K new dup files/day to ~800/day while still touching ~5K files/24h —
i.e. it now *overwrites* existing dups rather than appending new ones. Consequence:
**total file count (`ls | wc -l`) is no longer a reliable "is it running" signal** —
it can sit flat while the loop is actively rewriting. When auditing the loop, report
TWO numbers and diff them:
- `ls -1 .../custom-documents | wc -l` (net file count) — flat means overwrite mode
- `find .../custom-documents -type f -mmin -1440 | wc -l` (files touched in 24h) —
  non-zero means the loop is still writing regardless of net-count mode
A flat file count + high mtime count = overwrite mode (loop alive). Both flat = loop
actually stopped. So \"files modified last 24h\" in the live-state table must be
read as *rewrites*, not *new content*.

## Digest workflow (Altair overnight cron)

- Read in the priority order given in the cron prompt; spread across sessions, no rush.
- ALWAYS read the previous `anythingllm-digest-YYYY-MM-DD.md` in
  `/home/successbrian/memory/` FIRST — its "NEXT SESSION PLAN" lists exactly what
  to read next, and you should build on (not repeat) prior findings.
- **Verify a NEXT-SESSION-PLAN doc name before chasing it.** Prior digests sometimes
  reference a filename that no longer exists (e.g. `hashrate-harbor-affiliate-layers.md`
  was planned Aug 19 but never existed — the affiliate-commission detail actually lives
  in `affiliate-research.md` + `05_AFFILIATE_PREFERENCES.md`). Run a dedup'd
  `ls | grep -iE "<name>"` first; if it comes back empty, grep the topic keywords
  instead and note the dead reference in your digest so it isn't re-planned next session.
- **Resolve "does agent X / project Y actually exist" contradictions by checking the profile, not the docs.** The corpus is full of aspirational architecture docs describing agents/projects that were never built. To settle "active production vs no code": (1) `ls ~/.hermes/profiles/<name>/skills/` — a bare shell (0–1 skills) means unbuilt; (2) read the agent's own `<name>-AGENT.md` / `raw-<name>-status` for explicit state ("🚩 No code found", "in development, not launched"); (3) check the profile dir mtime — a very recent creation date = freshly stubbed, not a mature system. (Aug 25: ContactFlowCRM resolved to an empty Aug-23 shell this way.)
- Save to `/home/successbrian/memory/anythingllm-digest-$(date +%Y-%m-%d).md`.
- Include: docs reviewed, key findings, a live-state table (load / disk / gateway
  count / custom-docs file count), gaps & agents to fire/retire/rescope, top 3-5
  questions for Brian, next-session plan.
- The digest `.md` file is the SANCTIONED exception to the "no markdown" rule — it
  is the cron's deliverable, not a tracker file.

## Finding genuinely-new content (vs re-ingestion churn)

The re-ingestion loop rewrites thousands of duplicate JSONs daily (~8K files/day),
so `ls -lt` and raw `ls` are useless for answering "what changed since last digest."
To surface the *real* new content:

```bash
cd .../custom-documents
find . -type f -mmin -1440 | sed -E 's#^\./##' \
  | sed -E 's/-[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\.json$//' \
  | sort -u
```

Output = the unique set of NEW basenames in the last 24h — usually a handful of
real docs (daily-reflections, work orders, discovery-pipeline records) plus a few
junk/test files. Diff against the previous digest's "DOCUMENTS REVIEWED" table to
spot what's genuinely fresh. (`find -mmin -N` also gives the raw churn count.)

## Agent-state signal docs (freshest fleet state)

Three recurring doc families carry live ecosystem state — read these BEFORE general
browsing when you need "what is the fleet doing right now":

1. **`raw-meghan-alpha-memory-YYYY-MM-DD-<uuid>.json`** — Meghan Gamma's daily CEO
   memory snapshots (Cycle #, intel items processed, sub-agent count, consecutive
   errors, memory interval). The freshest single signal of whether the top
   orchestrator is alive and healthy. Read the latest date's first file.
   - **"Alive but idle" signature:** `0 intel items processed` + an empty/truncated
     decision field (literally `### DECISIONS` with nothing after it) = heartbeat is
     running but no work is flowing. Cross-check the Cycle # delta between two dated
     snapshots against the declared interval — e.g. ~3,900 cycles in ~4 days vs a
     15-min interval (~96/day) means the counter is spinning ~10× faster than real
     memory ticks. Flag this as "monitored but idle," not "healthy."
2. **`daily-reflection-<agent>-YYYY-MM-DD.md`** — clean authored reflections
   (DealDesk, Oliabo Lead, etc.). Only ~9 unique; the 900+ raw `*reflection*`
   files are re-ingestion dups. These carry the reusable "generic concept"
   patterns the self-improvement loop produces.
3. **`raw-order_NNN_*` / `raw-meghan-assist-1_NN_*`** — Meghan's work-order and
   module outputs; the numbering (`order_006`, `assist-1_07_...`) maps specs to
   their dispatch history.
