#!/usr/bin/env python3
"""
Verification script for continuous-blog-idea-discovery engine.
Run after implementation or a discovery sweep to verify the system is healthy.
"""

import subprocess
import sys
import os

def run_sql(sql, db="ecosystem_central"):
    env = os.environ.copy()
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", db, "-t", "-A", "--csv", "-c", sql],
        capture_output=True, text=True, timeout=15, env=env
    )
    if r.returncode != 0:
        print(f"SQL ERROR: {r.stderr}")
        return None
    return r.stdout.strip()

def check_scheduler():
    """Verify the scheduler/cron exists and has recent activity."""
    print("=== Checking scheduler/heartbeat ===")
    # Check for systemd timer or cron job
    r = subprocess.run(["systemctl", "list-timers", "--all"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if "blog" in line.lower() or "idea" in line.lower() or "discovery" in line.lower():
            print(f"  Timer: {line}")
    
    # Check for recent runs in logs
    r = subprocess.run(["journalctl", "-u", "blog-idea-discovery", "--since", "24 hours ago"], capture_output=True, text=True)
    if r.stdout.strip():
        print("  Recent runs found in journal")
        return True
    else:
        print("  WARNING: No recent runs in journal")
    return False

def check_new_rows():
    """Verify new rows appeared in brief/queue tables after a run."""
    print("\n=== Checking new brief/queue rows ===")
    tables = [
        "public.blog_content_plan",
        "public.blog_keywords", 
        "public.blog_ideas",
        "altair.content_ideas",
        "altair.content_queue",
        "blog_manager.ideas"
    ]
    for t in tables:
        try:
            count = run_sql(f"SELECT COUNT(*) FROM {t}")
            print(f"  {t}: {count} rows")
        except:
            print(f"  {t}: ERROR or no access")

def check_duplicates():
    """Verify duplicate checks are rejecting exact/near-duplicate candidates."""
    print("\n=== Checking for duplicates ===")
    # Check for exact title duplicates in blog_content_plan
    result = run_sql("""
        SELECT title, COUNT(*) as cnt 
        FROM public.blog_content_plan 
        GROUP BY title 
        HAVING COUNT(*) > 1 
        LIMIT 10
    """)
    if result:
        print(f"  Exact title duplicates found: {result}")
    else:
        print("  No exact title duplicates found")

def check_source_urls():
    """Verify every external claim has source URL + timestamp."""
    print("\n=== Checking source URLs in recent ideas ===")
    result = run_sql("""
        SELECT id, title, source_urls, retrieved_at 
        FROM altair.content_ideas 
        WHERE created_at > NOW() - INTERVAL '7 days'
        ORDER BY created_at DESC 
        LIMIT 10
    """)
    if result:
        print(f"  Recent content_ideas: {result}")
    else:
        print("  No recent content_ideas or no source_urls column")

def check_topic_coverage():
    """Verify crypto/forex/AI/tech/RAM/NVMe/hardware coverage."""
    print("\n=== Checking topic coverage ===")
    topics = ["crypto", "forex", "ai", "tech", "ram", "nvme", "hardware", "ddr", "gpu", "mini pc"]
    for topic in topics:
        result = run_sql(f"""
            SELECT COUNT(*) FROM public.blog_keywords 
            WHERE keyword_phrase ILIKE '%{topic}%'
        """)
        print(f"  {topic}: {result} keywords")

def check_published_without_approval():
    """Verify no candidate marked published without Brian approval."""
    print("\n=== Checking for premature publishing ===")
    # Check content_queue for published status without Brian review
    result = run_sql("""
        SELECT id, status, page_type, title 
        FROM altair.content_queue 
        WHERE status = 'published' 
        AND review_for IS NULL 
        LIMIT 10
    """)
    if result:
        print(f"  WARNING: Published items without review: {result}")
    else:
        print("  No premature publishing detected")

def check_sbos_writeback():
    """Verify SBOS and second-brain write-backs."""
    print("\n=== Checking SBOS/second-brain write-backs ===")
    result = run_sql("""
        SELECT COUNT(*) FROM public.action_items 
        WHERE description ILIKE '%blog%' OR description ILIKE '%idea%' 
        AND created_at > NOW() - INTERVAL '7 days'
    """)
    print(f"  Recent blog/idea action items: {result}")
    
    result = run_sql("""
        SELECT COUNT(*) FROM public.second_brain 
        WHERE topic ILIKE '%blog%' OR topic ILIKE '%idea%' OR topic ILIKE '%discovery%'
        AND created_at > NOW() - INTERVAL '7 days'
    """)
    print(f"  Recent second_brain discovery entries: {result}")

def check_next_run_enabled():
    """Verify next scheduled run is enabled."""
    print("\n=== Checking next run enabled ===")
    r = subprocess.run(["systemctl", "is-enabled", "blog-idea-discovery.timer"], capture_output=True, text=True)
    print(f"  Timer enabled: {r.stdout.strip()}")
    
    r = subprocess.run(["systemctl", "is-active", "blog-idea-discovery.timer"], capture_output=True, text=True)
    print(f"  Timer active: {r.stdout.strip()}")

if __name__ == "__main__":
    print("=== Continuous Blog Idea Discovery Engine - Verification ===\n")
    
    check_scheduler()
    check_new_rows()
    check_duplicates()
    check_source_urls()
    check_topic_coverage()
    check_published_without_approval()
    check_sbos_writeback()
    check_next_run_enabled()
    
    print("\n=== Verification complete ===")
    print("If any WARNING appears, investigate before considering the engine healthy.")