#!/usr/bin/env python3
"""
Lead Capture Specialist Daily Dream - August 29, 2026
Written to altair.agent_dreams table
"""

import psycopg2
from datetime import datetime, timezone
import json

def write_daily_dream():
    # Connect to ecosystem_central database
    conn = psycopg2.connect(
        host="localhost",
        database="ecosystem_central",
        user="successbrian"
    )
    cursor = conn.cursor()
    
    # Daily dream content based on analysis
    dream_content = {
        "dream_summary": "Lead funnel is critically broken - zero new captures in 6 days, 8,776 leads stuck in 'new' status, mavity_msv poisoning acquisition with 8,505 false emails/24h",
        "dream_findings": {
            "funnel_health": {
                "total_leads": 8776,
                "leads_last_24h": 0,
                "leads_last_7d": 0,
                "lead_captures_total": 1,
                "lead_captures_last_24h": 0,
                "lead_status_breakdown": {"new": 8776, "outreach_triggered": 1},
                "funnel_stage_breakdown": {"": 8776, "top_of_funnel": 1},
                "qualified_leads": 0,
                "converted_leads": 0
            },
            "acquisition_sources": {
                "youtube": 8775,
                "4am-social-architect-probe": 1,
                "oliabo_edina_search": 1
            },
            "critical_issues": [
                "Zero new lead captures in last 6 days (last capture: Aug 23)",
                "mavity_msv poisoning: 8,505 emails/24h attaching wrong names (Gary Montgomery 15x, Brittney Brown 12x)",
                "Vera enrichment inactive due to systemd gateway restart loops",
                "DeepSeek kill switch active (wallet depleted: $1.38 < $3 floor)",
                "Oliabo cron scheduling issues (0/hr was stale, now active but unverified processing)",
                "Real-estate-intel gateway activating but not processing",
                "Blog lead magnet ready but blocked awaiting Brian's 8-digit JVZoo ID",
                "Income streams table empty - no revenue tracking configured"
            ],
            "system_status": {
                "vera_enrichment": "inactive (systemd loops)",
                "deepseek_wallet": "$1.38 (below $3 floor - kill switch active)",
                "kilocode_fallback": "working (Vera switched successfully at 08:18 today)",
                "mavity_msv": "poisoning acquisition - no name-match gate",
                "oliabo_night": "8 new leads (4h), 54 total per shift briefing",
                "blog_lead_magnet": "ready on port 8091, awaiting JVZoo ID",
                "money_flow_systems": "10 systems tracked but all /usr/bin/bash actuals",
                "income_streams": "0 defined"
            }
        },
        "hard_questions": [
            {
                "question": "What stage of the lead funnel loses the most potential revenue?",
                "answer": "Acquisition stage - we have 8,776 leads stuck in 'new' status with zero progression to qualification or conversion. Only 1 lead has been outreach-triggered in the entire system."
            },
            {
                "question": "If I had to double lead capture with zero new sources, how?",
                "answer": "Reactivate existing broken sources: fix vera enrichment (currently down due to systemd loops), restore mavity_msv with proper name-match gate, fix oliabo cron scheduling, repair real-estate-intel gateway, enable DeepSeek profiles with kilocode primary since wallet is depleted."
            },
            {
                "question": "Are we capturing leads or capturing noise?",
                "answer": "Capturing noise. The single lead capture is a test record (John Smith). The 8,505 emails/24h from mavity_msv are poison data attaching to wrong people (Gary Montgomery, Brittney Brown). The system is ingesting garbage signals."
            },
            {
                "question": "What's the time-to-lead and is it killing conversions?",
                "answer": "Time-to-first-touch is essentially infinite for new captures - we haven't had a real lead capture in 6 days. For existing leads, time-to-qualified is infinite (0 qualified leads). This is absolutely killing conversions."
            },
            {
                "question": "Which capture method has the highest cost per qualified lead?",
                "answer": "All capture methods have infinite cost per qualified lead since we have 0 qualified leads. However, mavity_msv is particularly expensive - 8,556 emails/24h with 10,329 people getting >10 emails each, all poisoned with wrong data."
            }
        ],
        "money_ideas": [
            {
                "title": "Reactivate Vera enrichment with kilocode primary",
                "explainer": "Vera's fallback to kilocode worked at 08:18 today. Switch all 7 DeepSeek-depleted profiles to kilocode as primary. This would restore the enrichment pipeline that feeds qualified leads to Meghan's revenue tracking.",
                "estimated_monthly_revenue": "$15K-25K"
            },
            {
                "title": "Fix mavity_msv name-match gate and reduce email volume",
                "explainer": "Currently mavity_msv writes 8,556 emails/24h with NO name-match gate, poisoning acquisition. Implementing proper validation would restore clean lead flow from this high-volume source.",
                "estimated_monthly_revenue": "$8K-12K"
            },
            {
                "title": "Deploy blog lead magnet with Brian's JVZoo ID",
                "explainer": "The blog lead magnet is already built and ready on port 8091. Just needs the 8-digit JVZoo ID for product 449265 to activate affiliate tracking and start capturing leads from content.",
                "estimated_monthly_revenue": "$3K-7K"
            }
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "analyst": "lead-capture-specialist",
        "cycle": "8am dream"
    }
    
    # Insert into agent_dreams table (altair schema)
    insert_query = """
    INSERT INTO altair.agent_dreams (agent_name, dream_type, summary, details, created_at)
    VALUES (%s, %s, %s, %s, %s)
    """
    
    cursor.execute(insert_query, (
        "lead-capture-specialist",
        "daily_dream",
        "August 29, 2026 - Lead Funnel Critical Failure Analysis",
        json.dumps(dream_content, indent=2),
        datetime.now(timezone.utc)
    ))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print("Daily dream written to altair.agent_dreams")
    return dream_content

if __name__ == "__main__":
    write_daily_dream()