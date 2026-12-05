# SBOS Project Harness

## Overview
The SBOS Project Harness is a specialized script that manages all ecosystem money-making projects through gates, priorities, and phases. It complements the general SBOS orchestration system by focusing specifically on project lifecycle management.

## Location
`~/.hermes/scripts/project_harness/harness.py`

## Schedule
Runs 4x/day via cron at 8am, 12pm, 4pm, and 9pm CT.

## Responsibilities

### 1. Gate Checking
- Refreshes gate values by running source queries
- Updates gate status based on threshold comparisons
- Gates are HARD BLOCKERS — no project advances past a blocked gate
- Each stream has mapped gates; all must pass before stream can advance
- SBOS health gate checked first (no new projects if infra is sick)

### 2. Project Management
- Identifies all active planning-stage projects
- Detects stalled projects (no tasks in N days)
- Creates advancement tasks for stale projects based on priority thresholds:
  - Critical: 3 days
  - High: 7 days  
  - Medium: 14 days
  - Low: 30 days
- Handles gate-blocked projects by creating documentation tasks instead of escalation

### 3. Phase Management
- Creates sub-projects (phases) for streams with passing gates
- Only creates phases for streams where all gates are passing
- Uses predefined phase templates per stream:
  - mountain_north_rural_dispatch: Helena Plumber Network → Billings Expansion → MT/ID/WY Full Rollout
  - le-vel_promotion: Le-Vel Compliance Setup → SLC Launch
  - gotbackup_mlm: 90-Day Active Members → Team Expansion
  - cryptostreemz: Affiliate Setup → Skin Licensing
  - trafficstreemz: Traffic Rotation Setup → First Campaigns

### 4. Revenue Milestones
- Tracks per-stream progress toward revenue goals
- Money flow gates track progress (e.g., Affiliate $2k/month, Oliabo $5k/month)

### 5. Reporting
- Pushes status reports to AnythingLLM workspace 14
- Updates plan documentation at `/home/agents/workspace/plans/HARNESS_STATUS.md`

## Key Database Tables

### money_flow_gates
Tracks progress toward stream-specific revenue/milestone goals:
- `gate_key`: Unique identifier (e.g., `affiliate_2k_mo`, `oliabo_5k_mo`)
- `gate_name`: Human-readable name
- `gate_type`: revenue, milestone, compliance
- `threshold`: Target value to achieve
- `current_value`: Current progress
- `unit`: Measurement unit (dollars, count, boolean)
- `status`: open or passed

### stream_gates
Maps streams to their required gates:
- `stream_name`: e.g., `mountain_north_rural_dispatch`, `le-vel_promotion`
- `gate_key`: References money_flow_gates.gate_key

### projects
Stores project information:
- `id`: Primary key
- `title`: Project name
- `description`: Detailed description
- `goal_id`: Foreign key to goals table
- `status`: active, completed, planning
- `priority`: critical, high, medium, low
- `created_by`: Who created the project
- `created_at`, `updated_at`: Timestamps

### tasks
Stores work items:
- `id`: Primary key
- `title`: Task name
- `description`: Task details
- `assigned_to`: Who should perform the task (typically "altair" for harness-created tasks)
- `priority`: critical, high, medium, low
- `status`: pending, in_progress, completed, cancelled
- `created_by`: Who created the task (typically "altair")
- `worker_type`: Type of worker needed (scout, analyst, etc.)
- `created_at`, `updated_at`: Timestamps

## Workflow

1. **Check SBOS Health** - Verify no stale critical tasks and healthy systemd services
2. **Refresh All Gates** - Update gate values and statuses via source queries
3. **Get Planning Projects** - Find all projects with status='planning' linked to active goals
4. **Process Each Project**:
   - Calculate days in planning
   - Determine stream based on project/goal title keywords
   - Check stream gates (if not "general" stream)
   - Identify stalled projects (no tasks in 7 days)
   - For each project:
     * If blocked by gates: Create gate-blocked documentation task (low priority, 7-day dedup)
     * If past priority threshold: Create escalation task (priority based on urgency)
5. **Phase Management** - For streams with all gates passing, create Phase 1 if no phases exist
6. **Reporting** - Push JSON report to AnythingLLM and append to plan doc

## Key Logic Notes

### Stream Detection
Projects are mapped to streams based on keyword matching in title + goal_title:
- mountain_north_rural_dispatch: "mountain north", "rural dispatch", "plumber", "rural freeze", "steadyperson", "rural service"
- le-vel_promotion: "le-vel", "glp-1", "my fresh meals", "health promotion", "wellness", "slc"
- cryptostreemz: "crypto", "cryptostreemz"
- trafficstreemz: "traffic", "trafficstreemz"
- real_estate_investing: "real estate", "real_estate"
- gotbackup_mlm: "gotbackup"
- muncheye_intelligence: "muncheye"
- trading_desk: "trading", "forex", "options"
- hardware_ecosystem: "hardware", "dealsdesk", "flip", "ebay", "marketplace"
- affiliate_partnerships: "affiliate", "launch", "jzv"
- ai_appliance_stack: "ai appliance", "content", "audience"
- default: "general"

### Stale Project Detection
Uses LEFT JOIN to find the most recent task created by 'altair' for each project, then checks if it's older than the threshold.

### Dedup Mechanism
Prevents creating duplicate tasks for the same issue:\n- Gate-blocked tasks: 7-day dedup window\n- Escalation tasks: Configurable dedup window (default 72 hours)\n- Checks for existing tasks with similar title prefix created by 'altair' recently\n\n### SBOS Health Check
The harness performs an SBOS health check that includes:\n- Checking for stale critical tasks (critical tasks pending/in_progress for >48 hours)\n- Verifying specific systemd services are not in a failed state:\n  - altair-gateway.service\n  - veracrypt.service\n  - pgbouncer.service\n- Note: The sbos_health gate row is updated to reflect both the stale task check AND the systemd service check\n- If systemd services are failed, the harness forces the sbos_health gate to 'open' status regardless of the stale task check result\n\n## Error Handling
- Gate check errors: Don't block on check errors (return healthy=true by default)
- AnythingLLM push failures: Log warning but don't fail the harness
- Database errors: Proper connection closing in finally blocks

## Example Output
```\n[16:00:56] SBOS Project Harness starting...\n  SBOS health: PASS\n  Gates: 3/15 passed\n  Planning projects: 34\n  Stalled (7d no tasks): 0\n  Actions taken: 0\n  AnythingLLM: project-harness-20260904-160122\n  Plan doc updated\n[16:01:22] SBOS Project Harness done.\n```

## Related Concepts
- Works with the general SBOS orchestration system (goal → project → task → execute)
- Complements create_tasks.py which handles orphan goals → projects
- Focuses specifically on advancing existing planning-phase projects
- Reports status to AnythingLLM for visibility and audit trail