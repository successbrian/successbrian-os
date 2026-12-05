# Agent Ecosystem Schema — Core Tables

## Dreams & Communication
- `altair.agent_dreams(id, agent_name, dream_at, category, summary, key_findings[], mood, next_dream_focus, full_log)`
- `altair.knowledge_bridge(id, from_agent, to_agent, category, title, detail, actionable, urgency, status, created_at)`
- `altair.subscription_list(id, agent_name, subscribes_to, read_at_shift_start)`

## Task & Question Management
- `altair.dev_tasks(id, created_by, assigned_to, priority, category, title, description, suggested_fix, status)`
- `altair.question_engine(id, question, target, category, priority, status, answer, answer_source, asked_by)`
- `altair.weekly_goals(id, week_start, agent, goal, metric, target, status)`

## System Health & Audit
- `altair.ecosystem_health(id, check_time, gateways_ok, pipeline_completed, pipeline_failed, pattern_match_rate, issues_found)`
- `altair.system_audit(id, pillar, question, status, current_state, gap_description, priority, build_plan)`
- `altair.daily_did_it_work(id, check_date, category, goal, outcome, worked, root_cause, correction)`
- `altair.system_logs(id, source, level, message, details, logged_at)`

## Hardware & Pricing
- `altair.hardware_targets(id, category, make, model, igpu, cpu_arch, ram_type, max_ram, target_role, priority, notes)`
- `altair.hardware_price_history(id, target_id, price, vendor, in_stock, on_sale, checked_at)`

## Research & Knowledge
- `altair.research_insights(id, category, question, key_findings[], actionable, impact)`
- `altair.lyra_diagnoses(id, service_name, root_cause, suggested_fix, confidence, fix_worked)`

## MLM & Prospecting
- `altair.mlm_coordination(id, mlm_agent, priority, cooldown_hours, target_verticals[])`
- `people.people` — shared. Key fields: `mlm_companies[]`, `last_processed_by`, `lead_score`, `tags[]`

## Speaking & Growth
- `altair.speaking_ladder(id, step_number, step_name, description, status, completed_at)`

## Views & Functions
- `altair.open_questions` — pending/asked questions with days_waiting
- `altair.brians_questions` — questions for Brian only
- `altair.universal_inbox` — all unread knowledge bridge messages
- `altair.urgent_messages` — critical/important only
- `altair.today_scorecard` — did-it-work summary
- `altair.get_shift_briefing(agent, hours)` — what an agent should read at shift start
- `altair.can_prospect_for_mlm(person_id, agent)` — MLM dedup check
- `altair.get_available_prospects(agent, limit)` — safe prospects for MLM agent
