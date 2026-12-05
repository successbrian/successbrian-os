#!/usr/bin/env python3
"""
Saturday Summit Pre-Population Engine (7:30am)
===============================================
Queries agent metrics from llm_trainer + leads_db, computes AgentScore,
and pre-fills summit.round1_responses so the moderator has real data.

AgentScore = dreams*3 + KB_msgs + tasks_completed*2 + roi_score + revenue_bonus

Tier thresholds: A+ >= 20, A >= 10, B >= 5, C >= 1, D = 0

Dormant agents (zero activity in 7 days) get "NO DATA — No activity detected".

Installed at ~/.hermes/scripts/summit_prepopulate.py
Scheduled via cron: summit-prepopulate (30 7 * * 6, no_agent)

Usage: sudo -u successbrian python3 summit_prepopulate.py
"""
