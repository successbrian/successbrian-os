#!/usr/bin/env python3
"""
Saturday Summit — Agent Chase Sequence
When A2A pings get no real-time response (the default for cron-based agents),
this script force-triggers each agent's primary cron job so they process their inbox.

REQUIREMENTS: hermes CLI in PATH, psycopg2 Python package

USAGE:
  python3 summit-chase-sequence.py              # chase all agents
  python3 summit-chase-sequence.py --poll-only   # just check for responses

KNOWN BEHAVIOR (July 11, 2026):
- A2A messages ARE delivered successfully (37/37 confirmed sent)
- Agents do NOT process them in real-time unless running a live gateway
  (only oliabo-lead and openclaw-gateway typically run live)
- Forcing cron jobs makes agents wake up and process their inbox
- Responses go to intel_buffer (PostgreSQL) — checked automatically by this script
- Most agents on Gamma node will NOT respond to K11-Alpha A2A at all
"""
import json, os, subprocess, sys, urllib.request
from datetime import datetime, timezone

HERMES = os.path.expanduser("~/.local/bin/hermes")
A2A_HUB = "http://100.118.196.66:18087"

# Agent -> (profile, job_id)
AGENT_TRIGGERS = {
    "analytics-specialist": ("analytics-specialist", "analytics-daily-brief"),
    "arbitrage-scout": ("arbitrage-scout", "arbitrage-morning-scan"),
    "compassorbit-specialist": ("compassorbit-specialist", "1901000001-compassorbit-enrich"),
    "contactflow-lead": ("contactflow-lead", "2001000001-crm-pipeline-audit"),
    "dead-mlm": ("dead-mlm", "dead-mlm-search"),
    "deal-desk-web": ("deal-desk-web", "deal-desk-web-improve"),
    "dealsdesk": ("dealsdesk", "dealsdesk-cycle"),
    "general-scout": ("general-scout", "general-search-cycle"),
    "gotbackup": ("gotbackup", "d87d825102ca"),
    "gundry-followers": ("gundry-followers", "1780963323-gundry-search"),
    "lead-capture-specialist": ("lead-capture-specialist", "lead-capture-4h-sweep"),
    "lead-enricher": ("lead-enricher", "lead-enricher-search"),
    "lyra": ("lyra", "lyra-health-check"),
    "meghan-gamma": ("altair", "meghan-shift-briefing"),
    "monetization-specialist": ("monetization-specialist", "monetization-4h-sweep"),
    "muncheye": ("muncheye", "muncheye-2am-scan"),
    "pc-refurbish": ("pc-refurbish", "pc-refurbish-a2a-poll"),
    "realesate": ("realesate", "realesate-hunt-cycle"),
    "tax-liens": ("tax-liens", "tax-liens-hunt-cycle"),
    "trading-bot": ("trading-bot", "trading-bot-portfolio-scan"),
    "vibe-code-scout": ("vibe-code-scout", "vibe-code-8am-daily-scan"),
    "oliabo-atlanta": ("oliabo-atlanta", "1780963323-atlanta-search"),
    "oliabo-chicago": ("oliabo-chicago", "1780963323-chicago-search"),
    "oliabo-drjerry-zoom": ("oliabo-drjerry-zoom", "drjerry-find-leads"),
    "oliabo-duluth": ("oliabo-duluth", "oliabo-duluth-search-cycle"),
    "oliabo-edina": ("oliabo-edina", "30c8fcb13430"),
    "oliabo-followup": ("oliabo-followup", "oliabo-followup-cycle"),
    "oliabo-lead": ("oliabo-lead", "d8fb2dfbb6b6"),
    "oliabo-mankato": ("oliabo-mankato", "oliabo-mankato-search-cycle"),
    "oliabo-nashville": ("oliabo-nashville", "oliabo-nashville-search-cycle"),
    "oliabo-rochester": ("oliabo-rochester", "oliabo-rochester-search-cycle"),
    "oliabo-worthington": ("oliabo-worthington", "oliabo-worthington-search-cycle"),
    "blog-specialist": ("blog-specialist", "blog-specialist-2am"),
    "seo-specialist": ("seo-specialist", "seo-shift-2am"),
    "social-architect": ("social-architect", "social-architect-2am"),
    "blog-lead-scout": ("altair", "blog-lead-scout"),
}

def check_intel_buffer():
    """Poll intel_buffer for Round 1 responses."""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="/var/run/postgresql",
            dbname="leads_db",
            user="successbrian"
        )
        cur = conn.cursor()
        cur.execute(
            "SELECT source_agent, target_agent, substring(content, 1, 300) "
            "FROM intel_buffer "
            "WHERE (content ILIKE '%SCOPE%' OR content ILIKE '%CONTRIBUTION%' "
            "OR content ILIKE '%HARDEST%' OR content ILIKE '%ROUND1%') "
            "AND created_at > NOW() - INTERVAL '30 minutes' "
            "ORDER BY id DESC LIMIT 20"
        )
        rows = cur.fetchall()
        conn.close()
        return rows
    except ImportError:
        print("  [WARN] psycopg2 not installed — can't poll intel_buffer")
        return []
    except Exception as e:
        print(f"  [WARN] DB poll error: {e}")
        return []

def fire_job(agent_name, profile, job_id):
    """Fire a cron job to wake an agent."""
    try:
        result = subprocess.run(
            [HERMES, "cron", "run", "--profile", profile, job_id],
            capture_output=True, text=True, timeout=45
        )
        ok = result.returncode == 0
        detail = result.stdout.strip()[:80] or result.stderr.strip()[:80]
        return (ok, detail)
    except subprocess.TimeoutExpired:
        return (False, "timeout")
    except Exception as e:
        return (False, str(e)[:60])

def main():
    poll_only = "--poll-only" in sys.argv

    if not poll_only:
        print("=== SUMMIT CHASE SEQUENCE ===")
        print(f"Firing cron jobs for {len(AGENT_TRIGGERS)} agents...\n")

        fired, errors = 0, 0
        for agent_name, (profile, job_id) in sorted(AGENT_TRIGGERS.items()):
            ok, detail = fire_job(agent_name, profile, job_id)
            if ok:
                fired += 1
            else:
                errors += 1
            icon = "OK" if ok else "FAIL"
            print(f"  [{icon}] {agent_name} ({profile}): {detail[:60]}")

        print(f"\nFired: {fired}/{len(AGENT_TRIGGERS)}  Errors: {errors}")
    else:
        print("=== POLL ONLY MODE ===\n")

    # Poll for responses
    print("\nChecking intel_buffer for responses...")
    responses = check_intel_buffer()
    if responses:
        print(f"Found {len(responses)} response(s):")
        for src, tgt, content in responses:
            print(f"\n  From {src} → {tgt}:")
            for line in content.split("\n")[:8]:
                print(f"    {line}")
    else:
        print("No Round 1 responses in intel_buffer yet.")
        print("(Agents may write to their own profile databases instead.)")

    # Also check for meghan-alpha's cycle output — she's the most active responder
    print("\nChecking meghan-alpha activity (most recent intel_buffer entries):")
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="/var/run/postgresql",
            dbname="leads_db",
            user="successbrian"
        )
        cur = conn.cursor()
        cur.execute(
            "SELECT source_agent, created_at, substring(content, 1, 150) "
            "FROM intel_buffer ORDER BY id DESC LIMIT 3"
        )
        for src, ts, content in cur.fetchall():
            print(f"  [{ts}] {src}: {content[:120]}")
        conn.close()
    except:
        pass

if __name__ == "__main__":
    main()
