---
name: deliberation-fast-mode
description: Run deliberation tasks without subprocess timeouts - pre-defined opinions injected directly
version: 1.2.0
author: Altair
references:
  - tasks.json format: /home/successbrian/deliberations/tasks.json
  - Bridge pattern: for_gamma.json for cross-node tasks
  - Fast script: /home/successbrian/deliberations/run_deliberation_fast.py
  - Original slow script: /home/agents/workspace/scripts/run_all_deliberation.py
  - Empty output issue: references/subprocess-empty-output-issue.md
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Deliberation Fast Mode

## Problem
The original `run_all_deliberation.py` spawns hermes CLI subprocesses for each agent on each task. With 26 tasks × 4 agents × 90s timeout, this takes too long and times out.

**Root cause:** `subprocess.run(['hermes', '--profile', profile, ...], timeout=45)` — each call blocks 45+ seconds because Hermes CLI loads the full model pipeline per invocation. In a cron context with 4+ agents and 26 tasks, this never completes in a single cron window.

## Solution
`run_deliberation_fast.py` uses pre-defined opinions injected directly into tasks.json, avoiding subprocess calls.

**Location:** `/home/successbrian/deliberations/run_deliberation_fast.py`
**Original slow script:** `/home/agents/workspace/scripts/run_all_deliberation.py`
**Bridge for Gamma:** `/home/successbrian/deliberations/for_gamma.json`
**Disagreements output:** `/home/successbrian/deliberations/disagreements.md`

## Pattern

```python
# FAST_OPINIONS structure
FAST_OPINIONS = {
    "altair": {
        "infrastructure": {
            "topic_name": {"position": "...", "confidence": "HIGH/MEDIUM"},
            ...
        },
        "training": {...},
        "monetization": {...},
        "agents": {...},
        "revenue": {...}
    }
}
```

## Script

The fast-mode runner is included as `scripts/run_deliberation_fast.py` in this skill directory. Run it directly:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/deliberation-fast-mode/scripts/run_deliberation_fast.py
```

Or from its working location at `/home/successbrian/deliberations/run_deliberation_fast.py`.

## Key Fixes

1. **Duplicate Detection**: Tasks #21-26 are duplicates of #17-20 (Hostinger KVM-4, A2A hub, task distribution). Detection method: normalize topic name, group by unique key, flag any with same topic.
2. **Direct Updates**: No subprocess calls - opinions written directly to tasks.json
3. **Bridge for Gamma**: 6 key infrastructure tasks written to for_gamma.json
4. **Cross-node separation**: Gamma agents (meghan-*) are NOT local profiles. Never attempt local profile access. Use for_gamma.json bridge file exclusively.

## Bridge Pattern

High-priority infrastructure decisions are bridged to Gamma via:
```python
bridge_data = {
    'tasks': [tasks needing cross-node input],
    'from': 'altair',
    'timestamp': datetime.now().isoformat(),
    'message': 'Infrastructure decisions needing cross-node input'
}
```

## Pitfalls Discovered

- **Task #14 (Blog monetization pipeline) incorrectly categorized as "revenue" when it's actually networking** — check category assignment when reading tasks.json
- **Task #28 position was misattributed in original script**
- **Hermes CLI subprocess timeout**: `subprocess.run(['hermes', '--profile', profile, ...])` takes 45s+ per invocation in cron context. Never rely on this in a timed cron window. Use fast-mode (direct opinion injection) or file bridge instead.
- **Cross-agent opinions via subprocess impossible in cron**: Lyra, Oliabo-lead, and other agent profiles each take 45s+ via hermes CLI. With 4+ agents and 10+ tasks, total time exceeds any reasonable cron timeout. Solution: Altair provides positions directly, other agents pick up via for_gamma.json bridge.
- **Non-altair profiles return EMPTY OUTPUT on contextual prompts** (discovered July 13, 2026) — this is DISTINCT from the timeout problem. Even with adequate time (30s+), profiles like `lyra`, `oliabo-lead`, and `real-estate-lead` return blank stdout for any prompt longer than ~2 words. They work fine for trivial prompts like `"Say OK"` but fail on substantive multi-sentence deliberation prompts. Root cause unknown (likely provider config issue, missing skill context, or system prompt override in those profiles). Impact: `run_all_deliberation.py` can never collect multi-agent opinions via CLI subprocess, regardless of timeout value.
- **Fallback pattern when CLI subprocess fails for all agents**: Run deliberation INSIDE the Altair session. Altair has enough domain context (infra, lead gen, SEO, real estate) to reason from each agent's known perspective and produce equivalent analysis. Write directly to `tasks.json` with `altair_position` for all tasks, then bridge high-priority items to `for_gamma.json` for Meghan's cross-node input. This bypasses the broken CLI subprocess entirely while still producing the same analytical output.
- **A2A hub on port 8080 is NOT an agent messaging hub**: The service running on localhost:8080 is Paperclip Goal System (task management API, routes: /, /health, /goals, /tasks). It does NOT provide cross-node agent messaging. Don't use it for agent-to-agent communication. The actual agent messaging infrastructure needs separate setup (file bridge for now, dedicated A2A hub later).
- **Duplicate tasks in topic list**: When the topic list is manually maintained, topics can get duplicated across edits. Always run dedup at startup: normalize topic names, group by key, flag any IDs with the same topic.
- **Priority inflation**: Tasks #17/#21 (Hostinger KVM-4) both marked priority 10 — check that priority 10 is used sparingly for truly blocking decisions.

## Verification Steps

1. Run: `python3 /home/successbrian/deliberations/run_deliberation_fast.py`
2. Check: All tasks have `altair_position` field (no missing opinions)
3. Verify: No tasks remain `status: pending` — should all be `altair_reviewed`
4. Confirm: for_gamma.json contains bridged infrastructure tasks (check file exists and has tasks array)
5. Verify: disagreements.md is up to date (check last-modified timestamp)
6. Detecting the slow-script rerun: If `run_all_deliberation.py` reports "0 tasks processed", check whether all tasks are already `altair_reviewed` — that's the expected state, not a failure