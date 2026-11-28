# Restriction Audit — the Restriction Guard spec

**Staged into SuccessBrian OS: 2026-11-28.** Registration only — nothing built yet.

**Design source:** the intent–restriction audit of 2026-11-28 (Brian's order: "look into the reasons why my intent is overlooked and you write in too many restrictions that hold up the daily improvements, self healings, Intel discovery and more that I am truly wanting to see"). Full audit: `~/workspace/builds/intent-restriction-audit-2026-11-28.md` (Muse-side working copy); this file carries its section 4 (the fix spec) into the ecosystem as the build spec of record.

**Brian's ruling on the fix (2026-11-28 11:12 CST, verbatim): "Build it, but reports monthly."**

## Brian's amendment — monthly reporting

The audit spec (§4b) proposed a weekly sweep on alpha with a periodic ratification list. Brian's ruling keeps the build and sets the reporting cadence:

- The **sweep** runs on alpha's weekly rhythm (crontab + Lyra heartbeat, per the ruling-census precedent — NOT a Muse cron; the 2026-11-17 correction established that sweeps of Brian's record live in his ecosystem).
- The **grouped ratification list** for Brian — his words vs the enforced text, per item, keep/strike — is generated **MONTHLY** and delivered to Brian in chat by a separate Muse-side delivery job.
- **Monthly ratification file (the generator's output, the delivery job's input):**
  - Directory: `tools/restriction_audit/ratification/` in this repo.
  - Dated file per generation: `ratification-YYYY-MM-DD.md`.
  - Stable pointer the delivery job reads: `tools/restriction_audit/ratification/LATEST.md` (overwritten at each monthly generation with that month's list).

## 4a. Provenance rule for operative text (job bodies + standing instructions)

Every restriction clause in a cron job body, AGENTS.md lesson, or MEMORY.md ruling bullet must carry one of:

- `«Brian, YYYY-MM-DD: "verbatim quote"»` — class A, binding at the quote's scope; or
- the label **`ASSISTANT DEFAULT (provisional)`** — class B/C, binding only until the next ratification pass, and never citable downstream as "Brian's rule."

An unlabeled restriction is a defect, flagged like ruling_audit's no-quote class. This extends SBOS's ruling-provenance standard (2026-11-15) from *records of rulings* to *operative instructions* — the layer it currently misses.

## 4b. restriction_audit.py — extend the ruling_audit pattern to the operative layer

- **Home:** SBOS on alpha, `successbrian-os/tools/restriction_audit.py`, beside ruling_audit.py (Brian's ecosystem-first rule; general machinery belongs to SBOS). PM project: sibling `sbos-restriction-audit` (sbos-ruling-audit covers the record of rulings — daily logs + MEMORY.md; this guard covers operative text, with different outputs). A QA check beside 687 asserting the tool ran and its census is current.
- **Extractors:** (i) cron bodies — the projected files under `~/workspace/cron.d/` and `~/workspace/goals/*/crons/` (read-only copies of the saved definitions; spot-verified against cron.view), plus a Muse-side collector until the alpha tool can read them natively; (ii) AGENTS.md/MEMORY.md restriction lines. Clause detection: the same deterministic regex family as ruling_audit (never/do not/must not/read-only/flag-for-Brian patterns + quote extraction).
- **Classification:** Penny/Morpheus sweep + Sonic deep pass, same deliberation shape as ruling_audit: do Brian's quoted words, read plainly, carry this restriction at this scope? Output classes: **A-supported / B-widened / B-unquoted / C-no-quote / R-reverse** (a settled ruling contradicted or re-opened by operative text).
- **Output:** a ratification list filed as one Intel Bridge capture per new B/C/R flag (idempotent, state file — ruling_audit's pattern) plus the MONTHLY grouped ratification list (see Brian's amendment above), with his-words-vs-enforced-text shown per item. **The audit never edits or deletes anything** — flags are reported, corrections are Brian's (ruling_audit's standing rule, kept).
- **Cadence:** weekly sweep on alpha (crontab + Lyra heartbeat); monthly ratification generation + delivery.
- **Practice-level extension (for mechanism M6):** the audit also counts deferral markers in run logs ("no fix attempt", "not a cycle fix", "flagged for Brian") per job per week, so the unwritten restrictions show up as a number Brian can see, not just clauses.

## 4c. The standing 95% clause — template text for every job body

To be inserted, verbatim, into job bodies at creation and at the next edit of each existing body (Brian ratified the template's substance through his 2026-11-28 rulings — enrichment ≠ reach out; fix at 95% — applied the same day to the email review job, the lead-intel desk, the Spencer cycle, and four watcher jobs; the PM chain's s5 step performs the mechanical adoption into the remaining bodies):

> **95% CLAUSE (Brian, 2026-10-26 + 2026-11-11):** Within this job's scope, work you are 95% sure Brian wants — internal, reversible fixes, self-healing, intel discovery, data hygiene, queue draining — is DONE, not flagged: "if you are 95% or more sure on anything, please do it do it do it. code things solve problems, optimize." Surface to Brian only: (1) genuine choices he has not made; (2) destructive or structural actions; (3) outward actions — send, buy, publish, contact, deploy — which stay gated by his rulings. An unsure step never parks the sure ones: do the sure steps, name the unsure one in one line.

## 4d. Interim (Muse-side, labeled)

Until the alpha tool lands: the audit file is the census of record, and a Muse-side weekly check may re-run the census grep against the projected body files — labeled INTERIM in its body, with the migration path named (alpha tool + QA check above). No restriction is loosened by the audit itself; loosening happens only through Brian's ratification of the B/C list or his direct corrections, as with the email charter on 2026-11-28.

**Collector note (staging, 2026-11-28):** the cron-body corpus lives on the Muse VM as projected files (`~/workspace/cron.d/`, `~/workspace/goals/*/crons/`). Until restriction_audit.py reads them natively (an s1 design output: sync route or collector), a Muse-side collector supplies them to the alpha tool. This interim is labeled as such wherever it runs; the machinery of record is on alpha.

## 4e. Sunset for assistant defaults

An `ASSISTANT DEFAULT (provisional)` restriction that survives two ratification passes unexamined is escalated to the top of the next list — not auto-deleted (some defaults mirror real safety), but never allowed to become invisible standing law by age alone. Age is not provenance.

## Registration (2026-11-28)

- PM project `sbos-restriction-audit` (sibling of `sbos-ruling-audit` — see §4b note). Umbrella step `restriction-audit` (registration, DONE) → s1-extractors → s2-classification-pass → s3-deferral-counters → s4-monthly-ratification-generator → s5-body-adoption → s6-qa. All pri 50, origin brian.
- QA check registered beside 687 (pending-build state, per the chain): asserts the restriction census is current once s6 lands the live check.

---

## Addendum — 2026-11-28 11:19 CST: the guard is a QA desk harness (Brian's expanded ruling)

**Brian's ruling (2026-11-28 11:19 CST, verbatim, typos his):** "ok, to me this is a harness or a qa desk. we need it for coding, we need it for successbrian os, we need it for workers. this is all related also to that better documentation system I've been asking for. I want weekly reviews, not monthly. with Einstein or better. when a 95% fix happens, I want things recorded so this weekly check deep dogs and nahes sure after the fix that it does what I intended" [gloss: "deep dogs" = deep digs; "nahes" = makes].

Where this addendum conflicts with the sections above (the monthly amendment, §4b's cadence and deep-pass seat), this addendum governs. The earlier text stands as history.

### A1. Reframe — a harness / QA desk, not a standalone audit tool

This is a **harness** — a QA desk — under Brian's standing doctrine (2026-11-12: hire workflows, not agents; the durable asset is the process, not a persona). `restriction_audit.py` is demoted from "the tool" to **one check inside the desk**. The desk's working name: the **QA Desk harness** (project key `sbos-restriction-audit` kept for continuity; the desk is what the project builds).

### A2. Scope — three domains

The desk covers all three, and the restriction/provenance check runs across all three:

- **(a) Coding** — code changes, and the code's own instruction/record layer (what the code is told to be).
- **(b) SuccessBrian OS** — its machinery, tables, and tools.
- **(c) Workers** — cron job bodies, agent instructions, and worker behavior in practice (including the deferral practice §4b counts).

### A3. Documentation-system link — related, not merged by this ruling

Brian ties this desk to the better documentation system he has asked for. His words (2026-11-20, Blog planning chat, verbatim): "we may need a better system of tracking what software is actually supposed to do, and regular checks through that documentation to make sure it's actually doing it -- especially as we do updates to code and functions."

On record (2026-11-13): a document-map design — system documentation as one table (`successbrian_os.code_docmap`) with one-line anchors in code, append-only revisions, and an AnythingLLM push. That combined program was presented to Brian and its **doc-table ruling was PENDING at last record**.

**Honesty rule for this addendum:** Brian related the desk and the documentation system today; he did **not** rule the `code_docmap` table today. The table is NOT recorded as approved. Whether and how the desk joins the docmap is an **s2 design question**, to be proposed there — never assumed in the desk's build.

### A4. Weekly, not monthly — supersedes the 11:12 amendment

Two rulings stand on record: 2026-11-28 11:12 "Build it, but reports monthly" and 2026-11-28 11:19 "I want weekly reviews, not monthly." **The 11:19 ruling is current.** The desk's review AND its report to Brian are **weekly**: the sweep stays weekly (unchanged), and the grouped ratification list is generated weekly into `tools/restriction_audit/ratification/` (dated file per week + `LATEST.md` pointer, same shape as before, weekly cadence). The Muse-side delivery follows the same weekly cadence (handled outside this spec).

### A5. Einstein or better — the judgment seat

The desk's judgment layer — the classification deep pass (§4b) and the fix-intent verification dig (§A6) — runs on **Einstein or a better engine**. This supersedes §4b's earlier "Sonic deep pass" default for this desk. The deterministic layers (extractors, clause regexes, deferral counters) stay cheap-tier; judgment does not. Recorded as a PM decision on s2.

### A6. Second half of the desk — fix-intent verification

Every 95% fix is already recorded with its intent: under Brian's verification rule (2026-11-13), `successbrian_os.improvement_log` carries `intent` + `expected_effect` + `check_due_at`, and the Spencer cycle runs the individual due checks (one per cycle; verdicts worked / partial / did_not_work / too_early). That machinery stays where it is.

The desk's weekly review deep-digs the fix record **as a whole**, on the Einstein-or-better seat:

- fixes whose intent came due this week, with their verdicts;
- **overdue-unverified** fixes (`check_due_at` passed, no verdict recorded);
- **patterns**: repeat `did_not_work`, recurring fix areas, and fixes whose recorded intent traces to Brian's own words vs assistant paraphrase (the provenance question, applied to fixes).

Individual due checks stay with the cycle; the pattern judgment is the desk's, and it lands as a named section of the same weekly review Brian reads.

**Design choice (staging decision, labeled a proposal):** the fix-verification review is **folded into the s4 weekly-review-generator step as a named sub-scope**, not added as a separate chain step — one weekly review artifact, one cadence, one Einstein pass judging both halves; a separate step would split a single deliverable across two queues. Recorded as a PM decision on s4.

### A7. Chain amendments (2026-11-28, recorded via PM decisions)

- **Umbrella (13823):** amendment decision recorded — reframe (A1), three-domain scope (A2), documentation link (A3), weekly supersedes monthly (A4).
- **s2 classification pass (13825):** deep-pass seat amended Sonic → **Einstein or better** (A5).
- **s4 (13827):** rescoped from "monthly ratification generator" to the **weekly review generator**: produces the weekly review — restriction ratification list + fix-intent verification section (A6, folded in as a named sub-scope) — to `tools/restriction_audit/ratification/`, weekly.
- **QA:** check 827 (`restriction-audit-census-current`) was registered with a weekly interval (604800s) — it already fits the weekly cadence, **no change**. A second check is registered pending-build beside it for the fix-verification half: `restriction-audit-fix-verification-current` (enabled at s6 with the rest of the desk's live checks).
