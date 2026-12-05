# Goal Resilience — Try Different Approaches, Not Retries
Built Jul 29 2026. Script: /home/successbrian/scripts/goal_resilience.py (every 2h).
When 3+ tasks for a goal fail with zero completions: try DIFFERENT strategies.
Attempt 1: fundamentally different approach (scale vs optimize, replace vs fix).
Attempt 2: another strategy (different data source, different tool).
Attempt 3: third strategy (pre-filter, simplify, time-box).
Attempt 4 (all failed): escalate to Brian via BLOCKED GOAL.
Paperclip comparison: Paperclip retries same task 3x then marks retry_exhausted. SBOS tries 3 different strategies then escalates with context.
Strategy categories by goal type: pipeline→scale/change-source/filter, fix→rebuild/replace/bypass, wire→queue/poll/flatten, build→MVP/existing/manual-first.