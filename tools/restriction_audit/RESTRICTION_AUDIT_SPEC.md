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
