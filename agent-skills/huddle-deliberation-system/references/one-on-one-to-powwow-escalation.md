# One-on-One → Powwow Escalation Pattern
# Established: Aug 8, 2026 — MSV scraper audit

## When to Use
When a problem spans two agents' domains and requires shared ownership. Instead of one agent guessing the other's domain, run separate one-on-one huddles first, then a joint powwow for consensus and 100% ownership assignment.

## The Pattern

1. **Two one-on-one huddles** (in parallel) — each agent audits from their perspective:
   - Agent A (e.g., Lyra): infrastructure audit — processes, cron, systemd, resources
   - Agent B (e.g., Enrichment Specialist): data audit — throughput, quality, pipeline health

2. **Joint powwow** — both agents deliberate together using both audits:
   - Compare findings
   - Reach consensus on kill/keep
   - Assign 100% ownership to ONE agent
   - Define monitoring (production-based, not process-based)
   - Escalate ONLY the one thing they disagree on to Brian

3. **Execute** — the owning agent executes the kill list immediately

## The MSV Example

Problem: "MSV scrapers are dead." 19 processes, unclear what to kill.

Step 1: Lyra audit → 19 processes, 4 working, 4 dead-browser, 4 misconfigured, 3 blocked, 4 idle, 2 orphan
Step 2: Enrichment Specialist audit → 47K/24h from 4 working scrapers, #2 pipeline, 448K pending
Step 3: Joint powwow → kill 13 of 19, keep 6, Lyra owns MSV health 100%
Step 4: Execute kills immediately (systemctl mask to prevent respawn)

## Why This Pattern Works

- Each agent stays in their lane during audit (Lyra = infra, Enrichment = data)
- Both perspectives needed for the full picture
- 100% ownership means no "I thought YOU were watching that"
- One escalation to Brian (not two separate huddles with conflicting recommendations)
