# Session Detail: Skill Library Shedding (2026-09-13)

## Context
User directive: "stop upgrading Hermes Agent code", "take you rogue", "make you more customized", "shed all the pieces of hermes agent that I have not used"

## Action
Deleted 107 unused skills across categories:

### Creative/Visual (13)
- ascii-art, ascii-video, architecture-diagram, baoyu-infographic, claude-design, comfyui, design-md, excalidraw, humanizer, manim-video, p5js, popular-web-designs, pretext, sketch, songwriting-and-ai-music, touchdesigner-mcp

### Media (5)
- gif-search, heartmula, songsee, video-extraction, youtube-content

### Research/Academic (8)
- arxiv, blogwatcher, grounded-citations, llm-wiki, polymarket, research-paper-writing, verifiable-research-followup, authoritative-source-research

### Productivity/Generic (10)
- airtable, docx, google-workspace, nano-pdf, notion, obsidian, pdf, powerpoint, teams-meeting-pipeline, xlsx

### External Coding Agents (5)
- claude-code, codex, opencode, computer-use, hermes-agent

### Generic DevOps/Utils (20+)
- accumulating-file-safety, dogfood, hermes-cron-troubleshooting, hermes-health-check, issue-triage-pattern, knowledge-base-audit, service-health-check-patterns, verify-harness-gate-fixes, DeepSeek API Key Standing Order, telegram-409-approach, telegram-busreport-command, test-skill, test-skill-altair, test-skill-no-cross, test-vp-ops, thatsthem-slow-scraper-monitor, yuanbao, audio-content-planning, bedroom-companion-plan, blog-prospecting, contribute-research-idea, crewai-multi-agent-framework-pattern-matching-billions-runs, crypto-intelligence-scout, crypto-scout-api-complement, crypto-scout-social, crypto-skin-lead-capture, crypto-research-intel, daily-lead-reporting, github-user-bio-scouting, general-scout-tx-ed-contacts, gotbackup-efficient-lead-querying, gotbackup-heartbeat-cycle, gotbackup-lead-file-append-safe, gotbackup-lead-finding-heartbeat, gotbackup-lead-finding-workflow, gotbackup-leads-file-recovery, gotbackup-leads-file-safety, gotbackup-leads-file-verification, health-scout, here-now, immediate-test, intel-catalog, langgraph-stateful-multi-agent-orchestration-framework, llamaparse, openclaw-infrastructure, openhands, opportunity_scan, rural-dispatch-plumber-acquisition

## Result
- **Before**: ~405 skills
- **After**: ~298 skills (107 removed)
- **Retained**: Only skills directly relevant to SBOS ecosystem (DealsDesk, prospecting, revenue, infrastructure, monitoring, A2A, enrichment, n8n, email, social media, database, ML ops, note-taking for Obsidian)

## Downstream consequence (discovered Sep 15 2026)
Deleting `hermes-agent` (listed above under "External Coding Agents") silently
broke cron: 119/319 altair cron jobs referenced it via `"skill": "hermes-agent"`,
so once the altair gateway was restored those jobs were skipped at fire time with
"skill not found, skipping" — cron looked healthy, the jobs just no-oped for ~2
days. Recovery: `cp -r ~/.hermes/skills/autonomous-ai-agents/hermes-agent
~/.hermes/profiles/altair/skills/autonomous-ai-agents/`, then restart the gateway
to reload the skill registry; "skill not found" count → 0.

## Pattern for Future
When user says "shed unused pieces":
1. List all skills by category
2. Identify categories not used in recent sessions
3. **Check references BEFORE deleting** — `grep -rl '"<name>"' ~/.hermes/profiles/*/cron/jobs.json`
   (and any other by-name consumers). A referenced skill must be re-pointed or kept.
4. Delete in batches by category
5. Verify remaining skills match active workstreams
6. Document what was removed and why