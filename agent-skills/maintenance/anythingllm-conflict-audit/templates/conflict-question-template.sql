-- Reusable conflict-question INSERT for the AnythingLLM audit.
-- Target: ecosystem_central.public.questions (NOT altair.question_engine — dropped Aug 31).
-- Use dollar-quoting ($q$...$q$) so question_text can contain single/double quotes unescaped.
-- priority: 30 = low, 50 = medium, 70 = high. Match priority to impact (agent-count drift = medium, stale stub = low).
INSERT INTO ecosystem_central.public.questions
    (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
    ($q$AnythingLLM file <filename> says "<old claim>". Current reality: <verified fact>. Update or delete?$q$,
     'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open', 50,
     '{"category": "maintenance", "priority_level": "medium", "target_agent": "brian", "context_note": "Conflict resolution"}'::jsonb,
     now(), now(), now());
