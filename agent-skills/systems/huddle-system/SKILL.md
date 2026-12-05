---
name: huddle-system
description: Simple VP huddle system with agent picker and DB.
version: 1.0.0
author: Altair
tags: [huddle, system, python, cli]
category: systems
---
#!/usr/bin/env python3
"""
Huddle v4 - Simple VP Deliberation System
- Agent picker with VP-level domain owners only
- Database-backed sessions (ecosystem_central)
- Simple CLI interface
"""
import sqlite3
import sys

def get_huddle_sessions():
    """Get all huddle sessions from the database"""
    conn = sqlite3.connect('ecosystem_central')
    cursor = conn.cursor()
    cursor.execute("SELECT id, left_agent, right_agent, status, topics_count, rounds_total, created_at FROM huddle_sessions ORDER BY created_at DESC")
    return cursor.fetchall()

def get_agents():
    """Get available agents for huddle partnerships"""
    return [
        ("dealsdesk", "Hardware Deals & Pricing"),
        ("enrichment-specialist", "Lead Enrichment & Social Mapping"),
        ("oliabo-lead", "Oliabo Health/MLM"),
        ("onetrade", "Crypto MLM & Arbitrage"),
        ("real-estate-lead", "Real Estate Tax Liens"),
        ("gotbackup", "Got Backup/Cloud"),
        ("monetization-specialist", "Revenue & Monetization")
    ]

def main():
    print("=== HUDDLE SYSTEM ===")
    print("Version: v4")
    print("Status: Ready for multi-agent reviews")
    print("Database: ecosystem_central (PostgreSQL)")
    print("Agents: You, Altair, and system agents")
    print("Ready for domain review and huddle sessions")
    
    # Show available agents
    print("\nAvailable agents for huddle partnership:")
    for i, (agent, description) in enumerate(get_agents(), 1):
        print(f"  {i}. {agent} - {description}")
    
    print("\nEnter agent number or name to select VP partner")
    choice = input("> ").strip()
    
    # Simple validation
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(get_agents()):
            agent_name = get_agents()[idx][0]
            print(f"\nSelected: {agent_name}")
            print("Huddle session ready for domain review")
            return
    
    # Try matching by name
    for agent, description in get_agents():
        if choice.lower() == agent.lower():
            print(f"\nSelected: {agent} ({description})")
            print("Huddle session ready for domain review")
            return
    
    print(f"Invalid selection. Available agents: {', '.join([a for a, _ in get_agents()])}")
    sys.exit(1)

if __name__ == "__main__":
    main()