# Autonomous Huddle Scheduler — Reference

**Table:** `public.autonomous_huddle_schedule`
**Function:** `public.start_cross_vp_huddle(left_agent, right_agent, focus, left_goal, right_goal, initiated_by)`
**Executor:** `/home/successbrian/scripts/autonomous_huddle_executor.py` (cron: `*/15 * * * *`)

## Purpose
Manages recurring autonomous cross-VP huddles between Enrichment Specialist (left anchor) and 8 domain VPs (right). Runs every 6 hours per pair, 4 times/day per pair, 32 autonomous huddles/day total.

## Schedule Configuration

| ID | Left Agent | Right Agent | Frequency | Enabled | Next Run |
|----|------------|-------------|-----------|---------|----------|
| 1 | enrichment-specialist | oliabo-lead | 0 */6 * * * | true | 6-hour rolling |
| 2 | enrichment-specialist | gotbackup | 0 */6 * * * | true | 6-hour rolling |
| 3 | enrichment-specialist | onetrade | 0 */6 * * * | true | 6-hour rolling |
| 4 | enrichment-specialist | lynked-up | 0 */6 * * * | true | 6-hour rolling |
| 5 | enrichment-specialist | dealsdesk | 0 */6 * * * | true | 6-hour rolling |
| 6 | enrichment-specialist | real-estate-lead | 0 */6 * * * | true | 6-hour rolling |
| 7 | enrichment-specialist | monetization-specialist | 0 */6 * * * | true | 6-hour rolling |
| 8 | enrichment-specialist | vera | 0 */6 * * * | true | 6-hour rolling |

## Table Schema
```sql
CREATE TABLE public.autonomous_huddle_schedule (
    id SERIAL PRIMARY KEY,
    left_agent TEXT NOT NULL,
    right_agent TEXT NOT NULL,
    frequency_cron TEXT NOT NULL,  -- cron expression
    focus_template TEXT NOT NULL,
    left_goal_template TEXT,
    right_goal_template TEXT,
    max_rounds INTEGER DEFAULT 3,
    enabled BOOLEAN DEFAULT true,
    last_run_at TIMESTAMPTZ,
    next_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Focus Templates (per right agent)

| Right Agent | Focus Template | Left Goal Template | Right Goal Template |
|-------------|---------------|-------------------|---------------------|
| oliabo-lead | Improve ecosystem enrichment with Oliabo Lead needs | Align enrichment pipeline output with Oliabo city targeting and lead qualification criteria | Provide Oliabo city targeting, lead quality thresholds, and domain-specific enrichment requirements |
| gotbackup | Improve ecosystem enrichment with Got Backup needs | Align enrichment pipeline output with Got Backup target professions and lead qualification | Provide Got Backup target professions, geographic priorities, and enrichment requirements |
| onetrade | Improve ecosystem enrichment with OneTrade crypto needs | Align enrichment with crypto trader/MLM archetype detection | Provide crypto trader signals, MLM crossover patterns, arbitrage indicators |
| lynked-up | Improve ecosystem enrichment with LynkedUP professional network needs | Align enrichment with LynkedUP professional demographics and networking signals | Provide LynkedUP professional demographics, industry verticals, networking activity signals |
| dealsdesk | Improve ecosystem enrichment with DealsDesk hardware sourcing needs | Align enrichment with hardware component sourcing and pricing intelligence | Provide DealsDesk component categories, pricing thresholds, sourcing signals |
| real-estate-lead | Improve ecosystem enrichment with Real Estate Intel needs | Align enrichment with tax lien investor and property owner profiling | Provide real estate investor signals, property ownership patterns, lien indicators |
| monetization-specialist | Improve ecosystem enrichment with Monetization strategy needs | Align enrichment with revenue funnel optimization and conversion signals | Provide monetization funnel stages, conversion indicators, revenue attribution data |
| vera | Improve ecosystem enrichment with Vera verification needs | Align enrichment output with Vera verification pipeline requirements | Provide Vera verification rules, confidence thresholds, false positive patterns |

## Function: start_cross_vp_huddle

```sql
CREATE OR REPLACE FUNCTION public.start_cross_vp_huddle(
    p_left_agent TEXT,
    p_right_agent TEXT,
    p_focus TEXT,
    p_left_goal_template TEXT DEFAULT NULL,
    p_right_goal_template TEXT DEFAULT NULL,
    p_initiated_by TEXT DEFAULT 'brian'
) RETURNS UUID AS $$
DECLARE
    v_session_id UUID;
    v_left_domain TEXT;
    v_right_domain TEXT;
BEGIN
    -- Validate both agents exist in huddle_vps and are active
    IF NOT EXISTS (SELECT 1 FROM public.huddle_vps WHERE agent = p_left_agent AND active = true) THEN
        RAISE EXCEPTION 'Left agent % not found or inactive in huddle_vps', p_left_agent;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM public.huddle_vps WHERE agent = p_right_agent AND active = true) THEN
        RAISE EXCEPTION 'Right agent % not found or inactive in huddle_vps', p_right_agent;
    END IF;
    
    -- Get domains for auto-goal generation
    SELECT domain INTO v_left_domain FROM public.huddle_vps WHERE agent = p_left_agent;
    SELECT domain INTO v_right_domain FROM public.huddle_vps WHERE agent = p_right_agent;
    
    -- Create session
    INSERT INTO public.huddle_sessions (
        left_agent, right_agent, focus, left_agent_goal, right_agent_goal, initiated_by, status
    ) VALUES (
        p_left_agent, p_right_agent, p_focus, p_left_goal_template, p_right_goal_template, p_initiated_by, 'active'
    ) RETURNING id INTO v_session_id;
    
    -- Auto-generate goals if not provided
    IF p_left_goal_template IS NULL THEN
        UPDATE public.huddle_sessions 
        SET left_agent_goal = format('Improve %s ecosystem alignment with %s (%s)', v_left_domain, p_right_agent, v_right_domain)
        WHERE id = v_session_id;
    END IF;
    
    IF p_right_goal_template IS NULL THEN
        UPDATE public.huddle_sessions 
        SET right_agent_goal = format('Provide %s requirements and feedback to %s (%s)', v_right_domain, p_left_agent, v_left_domain)
        WHERE id = v_session_id;
    END IF;
    
    -- Notify participants
    PERFORM public.notify_huddle_participants(v_session_id);
    
    RETURN v_session_id;
END;
$$ LANGUAGE plpgsql;
```

## Key Queries

```sql
-- View all schedules with next run times
SELECT left_agent, right_agent, frequency_cron, last_run_at, next_run_at, enabled
FROM public.autonomous_huddle_schedule
ORDER BY next_run_at;

-- View autonomous sessions
SELECT id, left_agent, right_agent, focus, status, started_at, ended_at
FROM public.huddle_sessions
WHERE initiated_by = 'autonomous'
ORDER BY started_at DESC;

-- View goals created by autonomous huddles
SELECT g.id, g.title, g.priority, g.status,
       COUNT(p.id) as projects, COUNT(t.id) as tasks
FROM public.goals g
LEFT JOIN public.projects p ON g.id = p.goal_id
LEFT JOIN public.tasks t ON p.id = t.entity_id AND t.entity_type = 'project'
WHERE g.source = 'autonomous_huddle'
GROUP BY g.id
ORDER BY g.created_at DESC;
```

## Tuning Parameters

| Parameter | Current | Notes |
|-----------|---------|-------|
| Frequency | 6 hours | `0 */6 * * *` — 4x/day per pair |
| Deliberation rounds | 3 | Hardcoded in executor |
| Round delay | 3 seconds | Between A2A messages |
| Auto-goal generation | Enabled | Uses agent domains from huddle_vps |
| Review flag | Altair + Meghan | knowledge_bridge + A2A |

## Future Enhancements

1. **Dynamic frequency** — Adjust based on issue velocity (more huddles when issues spike)
2. **Hysteresis** — Skip if no new issues since last huddle
3. **Conflict detection** — Avoid simultaneous huddles with same agent
4. **Adaptive rounds** — More rounds for complex domains (crypto, real estate)
5. **LLM-based agreement extraction** — Replace template extraction
5. **Structured deliberation protocol** — Propose → Counter → Synthesize → Agree