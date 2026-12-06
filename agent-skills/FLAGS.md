# FLAGS — curation findings from the 2026-12-05 consolidation

Findings for Brian. Nothing in this file was acted on beyond the two rulings of 2026-12-05 (single skills home; DeepSeek cloud removal) and the delegation upgrade. Source copies of everything live in `~/backups/agent-skills-consolidation-2026-12-05/` on alpha.

## 1. Removed per ruling — DeepSeek cloud skills (not carried into agent-skills/)

- `deepseek/` (incl. `deepseek-fallback-chain`) — a DeepSeek cloud API skill.
- `deepseek-standing-order/` — the DeepSeek API-key standing order (already disabled in Altair's config).
- `enrichment-model-constraints/` — documents the constraints of calling the DeepSeek cloud API (deepseek-v4-pro) for enrichment; classified DeepSeek-cloud-purpose.

## 2. DeepSeek scrub — what was edited in the copies here

- **48 SKILL.md files** had live DeepSeek-cloud instructions string-edited to the Sonic-only pattern (routing/eligibility tables, extraction pipelines, provider/fallback chains, balance gates, key handling, config blocks): brian-communication/snappy-intake, content/content-monolith, devops/{autonomous-worker-pattern, brain-delegation, ecosystem-deepnight-coordination, ecosystem-librarian, ecosystem-operations, enrichment-pipeline-readiness, event-driven-agent-architecture, fix-registry, free-llm-routing, huddle-deliberation, infrastructure-planning, kilocode-model-selector, knowledge-freshness, llm-api-validation, llm-failure-auto-fixer, llm-failure-auto-fixer-enhanced, llm-failure-resilience, lyra-auto-healing, meghan-ceo-dream-cycle, model-fleet-health, sbos-autonomous-monitor, self-healing, serendipity-ecosystem-integration, serendipity-mini-dig, service-monitoring-timeout-handling}, ecosystem/{ask-gemini-ecosystem-collab, ecosystem-health-check, openclaw-gateway-config, pipeline-healthcheck-repair}, enrichment/enricher-script-maintenance, huddle-deliberation-system, huddle-execution-patterns, infrastructure/{model-provider-rules, openclaw-customization}, integrations/anythingllm-knowledge-verification, lead-generation/gotbackup-lead-operations, mlops/{model-fleet, model-routing}, monitoring/{inference-backend-optimization, production-alert-diagnostics}, operations/structural-background-execution, prospecting/{people-discovery-swarm, tax-forfeiture-lead-agent}, sat-ecosystem-deep-dive, saturday-deliberation, sbos/sbos-financial-analysis, task-pipeline-management, training/ecosystem-training-review, cron/llm-resilience-patterns, data-pipeline/enrichment-pipeline-management, enrichment/organization-enrichment-pipeline, devops/{kanban-orchestrator, gateway-systemd-env-check}, monitoring/production-alert-response-workflow, two-layer-cron-bug-pattern.
- **36 skills** carry the Sonic-only banner retiring DeepSeek-cloud material embedded in log-accumulated bodies whose standing procedures referenced the lane.
- Credential-shaped lines inside two skills (people-discovery-swarm, ecosystem-operations) were removed/replaced by pattern without being reproduced anywhere.
- **Left untouched as local models:** Einstein/REAP 150B (DeepSeek V4 Flash REAP via Colibri), local DeepSeek-R1 ladders, DeepSeek-Coder-V2 / V4 hardware listings, sunday-briefing-system, mlops obliteratus, red-teaming/godmode.
- **Left in place as history (flagged, not rewritten):** the dominant pattern in the library is dated Sep–Oct 2026 incident narration (DeepSeek balance hard-stops, 402 cascades, deprovisioning postmortems) inside monitoring/devops skills — e.g. production-reaction-engine, production-alert-response-workflow, gateway-lifecycle-management, llm-failure-auto-fixer-enhanced session logs. Four skills' reference indexes still point at the excluded skills' files as historical references (monitoring/inference-backend-optimization, devops/free-llm-routing, devops/ecosystem-operations, enrichment/enricher-script-maintenance). Scripts under skills' `scripts/` dirs that reference DeepSeek were not edited (dated tooling; the SKILL.md bodies no longer instruct their use for the cloud lane).

## 3. Other cloud lanes found as working instructions — FLAGGED, untouched (ruling named DeepSeek only)

- **Groq** appears as a working fallback lane in 15 SKILL.md files: devops/{enrichment-monolith, ecosystem-orchestration, llm-api-validation, free-llm-routing, autonomous-worker-pattern, vera-enrich-task-queue-verification, gemini-ecosystem, llm-failure-auto-fixer, ecosystem-deepnight-coordination, sbos-autonomous-monitor}, ecosystem/openclaw-gateway-config, data-pipeline/enrichment-pipeline-management, mlops/model-fleet, enrichment/{organization-enrichment-pipeline, multi-source-enrichment-pipeline}. (Brian's 2026-12-04 ruling keeps daily cloud lanes in the system but unwired as agent fallbacks; these skill bodies still instruct their use.)
- **b.ai** mentions: prospecting/forex-scout, devops/free-llm-routing, mlops/evaluation/weights-and-biases, llm-configuration-verification, cron/llm-resilience-patterns.
- **Kilo / OpenRouter / Gemini API chains**: devops/free-llm-routing is built around them; devops/kilocode-model-selector and the kilocode-* skill family are fallback-era artifacts whose premise (a model-selector lane) predates Sonic-only. devops/llm-fallback-provider-monitor monitors a fallback catalog that no longer matches the Sonic-only fleet.

## 4. Duplicate / overlapping skill sets (not merged — findings only)

- `brian-communication` vs `brian-communication-refined` — two generations of the same skill.
- The huddle family: `huddle`, `huddle-system`, `huddle-deliberation`, `huddle-deliberation-system`, `huddle-execution-patterns`, `huddle-management`, `huddle-management-system`, `systems/huddle-system`, `devops/huddle-deliberation`, `huddle/auto-huddle-execution-patterns` — at least 10 overlapping huddle skills.
- `devops/llm-failure-auto-fixer` vs `devops/llm-failure-auto-fixer-enhanced` — base + enhanced generations.
- Loose memos duplicating skills: `loose/second-brain-write.md` and `loose/knowledge-bridge-write.md` cover ground also held by skill directories.

## 5. Hermes-global variants preserved

14 categories existed in both Altair's library and the Hermes-global set with DIFFERENT content (apple, autonomous-ai-agents, creative, devops, email, github, media, mlops, note-taking, productivity, prospecting, research, social-media, software-development). Altair's are canonical; the global variants sit in `loose/variants/<name>--hermes-global/` with SKILL.md renamed to SKILL.variant.md (non-discoverable). 3 categories were identical in both (data-science, here-now, smart-home) — single copy kept.

## 6. Cross-profile drift (not harvested, per the consolidation spec)

The other ~30 Hermes profiles keep their own profile-local skills dirs, still searched locally. Hundreds of same-name skills differ between profiles (each profile accumulated its own copy of bundled and shared skills at different versions). The shared library was built from the three specified sources only (Altair, Hermes-global, OpenClaw); profile-unique skills were NOT harvested into it. A future curation pass could diff each profile against this library and retire local duplicates so the shared copy wins everywhere.

## 7. Conversion candidates — processes that should write tasks (Brian's ruling, 2026-12-05 10:12 CST)

Flagged with evidence; live machinery NOT rewritten in this pass:

- `successbrian-os/tools/agent_wake.py` — subprocess-runs full agent sessions per wake (on record: wakes timing out at 1200s); a wake should dispatch tasks and return.
- `successbrian-os/tools/altair_heartbeat_v4pro.py` — calls the Sonic chat endpoint directly for heartbeat work inline.
- `~/.hermes/scripts/heartbeat_enrichment_people.py` — enrichment (bulk work) executed inside a heartbeat.
- `~/.hermes/scripts/cli_heartbeat.py`, `a2a_heartbeat.py`, city heartbeat shells (atlanta/chicago/nashville), `summit_dormant_wakeup.py` — heartbeat/wake surfaces to audit for inline work.
- `successbrian-os/tools/meghan_heartbeat.py`, `heartbeat_builder.py`, `wake_lib.py` — the wake/heartbeat support library; conversion starts here.
- Altair's profile carries **341 cron jobs** (Lyra's: 6); the agent-driven subset runs work inside Sonic sessions instead of writing queue jobs.
- OpenClaw gateway heartbeat (openclaw.json `agents.defaults.heartbeat`) — Meghan's heartbeat turns run on Sonic; same conversion candidate class.
- Already converted (the model to copy): Lyra's pulse/clerk machinery and the engine queues themselves — deterministic scripts + queue workers, not Sonic sessions.

## 8. Loose-file oddities

- `loose/enrichment-pipeline-diagnostics` — a file with no extension.
- `loose/lead_capture_dream.py` — a Python script that lived at a skills root.
- Altair's dot-state (.curator_backups, .usage.json, .archive, etc.) was NOT copied — it is runtime/curator state, left in place and backed up.

## 9. Wiring boundaries to know

- Hermes skills-hub installs (`tools/skills_hub.py`) still land profile-local; only the agent-authored create path was redirected to the shared library.
- Running Hermes gateways adopt the loader patch at their next restart (Altair's gateway was restarted 2026-12-05 and verified active; the other profile gateways pick it up as they cycle).
- OpenClaw's prompt catalog still truncates by design (MAX_SKILLS_IN_PROMPT / prompt-char budget); discovery via `openclaw skills list`/`info` covers all 497 skills after the `maxSkillsLoadedPerSource` raise.

## 10. Deletions executed 2026-12-05 (Brian's order: "delete them")

Deleted from the library (recoverable from git history and the
2026-12-05 consolidation backup):
- Fallback era: devops/free-llm-routing, llm-fallback-provider-monitor,
  devops/kilocode-model-selector, devops/kilocode-model-health-check,
  devops/kilocode-model-health-monitor, devops/kilocode-model-sync-hygiene.
- Huddle family (huddles retired as a practice, Brian 2026-12-05 11:04):
  huddle, huddle-deliberation-system, huddle-execution-patterns,
  huddle-management, huddle-management-system, huddle-system,
  devops/huddle-daily-cycle, devops/huddle-deliberation,
  systems/huddle-cycle-operations, systems/huddle-scan-session-notes,
  systems/huddle-system.
- Dated snapshots: memory-aug2026, prospecting/forex-scout-tier-history,
  prospecting/business-credit-scout-sep2026,
  prospecting/business-credit-scout-cycle-aug27-hn-sweep,
  prospecting/business-credit-scout-showhn-github.
- Superseded generations: brian-communication/SKILL.md retired
  (brian-communication-refined is canonical) — its unique sub-skills
  (snappy-intake, altair-operating-rhythm, daily-talker,
  fine-detail-gap-scan) are NOT superseded and were KEPT.
  devops/llm-failure-auto-fixer handled the same way against
  llm-failure-auto-fixer-enhanced.
- HELD, not deleted: the "bannered" group. The Sonic-only banner inside
  ~41 SKILL.md files retires the DeepSeek MATERIAL in those bodies; the
  skills themselves include live ones (saturday-deliberation,
  lead-generation/gotbackup-lead-operations, monitoring/production-*,
  devops/meghan-ceo-dream-cycle, devops/brain-delegation). Deleting the
  group would delete live operations. Awaiting Brian's separate call.

## 11. Huddle eradication completed 2026-12-06 (Brian's order: "let's get rid of huddles completely")

The 2026-12-05 pass deleted the huddle skill family from this library and
retired the practice; the 2026-12-06 pass removed the machinery itself,
everywhere it still lived:
- Library: the remaining huddle files inside other skills (the
  autonomous_huddle_executor.py + .pyc and autonomous_huddle_schedule.sql
  in devops/enrichment-monolith, verify_auto_huddle.sh /
  verify-auto-huddle.py, and the huddle reference files in
  devops/ecosystem-orchestration, devops/ecosystem-deepnight-coordination,
  ecosystem-health-scan, monitoring/ecosystem-monitoring) — 18 files.
- Altair's profile-local skills tree: the full huddle family
  (huddle, huddle-system, huddle-deliberation-system,
  huddle-execution-patterns, huddle-management, huddle-management-system,
  devops/huddle-deliberation, devops/huddle-daily-cycle,
  systems/huddle-system, systems/huddle-cycle-operations,
  systems/huddle-scan-session-notes, plus .archive copies) — 15
  directories and 19 further huddle files.
- autonomous-huddle-executor.service unit file removed (was stopped +
  disabled 2026-12-06); its program_registry row deleted; the seed list
  (tools/pm/program_registry_seed.py) and the daywatch WATCH_SERVICES
  (tools/daywatch/morpheus_watch.py) no longer name it.
- Altair's jobs.json: all 12 huddle jobs deleted (the 3 daily-huddles,
  altair-morning-huddle, huddle-management-scan,
  huddle-management-daily-cycle, SBOS Auto-Huddle, and the 5
  ping-before-huddle-slot jobs).
- Huddle data stores in Altair's profile (huddle_system.db, the 9am
  huddle SQL files, huddles/ transcripts, 55 huddle-system inbox
  notifications) and the standalone huddle programs in ~/scripts,
  ~/ (huddle_*.py), and ~/.local/bin — deleted. Verified before deletion:
  no Brian-participating content (huddle messages were agent-to-agent
  only: system/dealsdesk/enrichment-specialist/altair).
- NOT touched (historical record, not machinery): second-brain entries,
  the era-stamped extraction bundles/report, git history, Altair's
  memories/reports/plans documents, logs, and the loose/salvaged-2026-12-05
  archive (awaiting its own keep/retire pass).
