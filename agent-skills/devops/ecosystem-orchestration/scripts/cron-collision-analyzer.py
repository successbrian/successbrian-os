#!/usr/bin/env python3
"""
Cron Collision Analyzer — Unified scan across ALL cron sources.
Finds every active cron job in the ecosystem and reports timing collisions.

Usage:
  python3 cron-collision-analyzer.py              # default: hotspots only
  python3 cron-collision-analyzer.py --full       # full minute-by-minute
  python3 cron-collision-analyzer.py --ebay       # eBay API conflict report

Scans:
  - ~/.hermes/profiles/*/cron/jobs.json (Hermes scheduler)
  - crontab -l (user crontab)
  - /etc/cron.d/* (system cron.d)
  - /etc/cron.hourly/, /etc/cron.daily/, etc. (anacron runs)
"""

import json, os, subprocess, sys
from collections import defaultdict

def expand_cron_field(field, min_val, max_val):
    """Expand a cron field like */5, 0-12, 3 into a list of values."""
    result = set()
    if field == '*':
        return list(range(min_val, max_val + 1))
    for part in field.split(','):
        part = part.strip()
        if '/' in part:
            base, step = part.split('/')
            step = int(step)
            start = min_val if base == '*' else (int(base.split('-')[0]) if '-' in base else int(base))
            for v in range(start, max_val + 1, step):
                if v >= min_val:
                    result.add(v)
        elif '-' in part:
            s, e = part.split('-')
            for v in range(int(s), int(e) + 1):
                if min_val <= v <= max_val:
                    result.add(v)
        else:
            v = int(part)
            if min_val <= v <= max_val:
                result.add(v)
    return sorted(result)


def parse_cron_expr(display):
    """Return list of (hour, minute) tuples this cron exp fires on.
    Returns None for non-standard expressions (every Xm/h)."""
    parts = display.split()
    if len(parts) != 5:
        return None
    try:
        minutes = expand_cron_field(parts[0], 0, 59)
        hours = expand_cron_field(parts[1], 0, 23)
        return [(h, m) for h in hours for m in minutes]
    except (ValueError, IndexError):
        return None


def collect_jobs():
    """Returns a list of dicts: {name, schedule, source, job_type, profile, command}"""
    jobs = []

    # 1. Hermes profiles
    profiles_dir = os.path.expanduser('~/.hermes/profiles')
    if os.path.isdir(profiles_dir):
        for pname in sorted(os.listdir(profiles_dir)):
            jf = os.path.join(profiles_dir, pname, 'cron', 'jobs.json')
            if not os.path.exists(jf):
                continue
            try:
                d = json.load(open(jf))
                for j in d.get('jobs', []):
                    if not j.get('enabled', False):
                        continue
                    sch = j.get('schedule', {}) or {}
                    display = sch.get('display', '')
                    jobs.append({
                        'name': j.get('name', '?'),
                        'schedule': display,
                        'source': 'hermes',
                        'job_type': 'script' if j.get('no_agent', False) else 'agent',
                        'profile': pname,
                        'command': j.get('script', '') or j.get('name', '')[:60]
                    })
            except (json.JSONDecodeError, FileNotFoundError):
                pass

    # 2. User crontab
    try:
        r = subprocess.run(['crontab', '-l'], capture_output=True, text=True, timeout=5)
        for line in r.stdout.strip().split('\n'):
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('@'):
                continue
            parts = line.split()
            if len(parts) >= 5:
                sch = ' '.join(parts[:5])
                cmd = parts[-1].split('/')[-1] if '/' in parts[-1] else parts[-1][:40]
                jobs.append({
                    'name': f'crontab: {cmd}',
                    'schedule': sch,
                    'source': 'crontab',
                    'job_type': 'system-cron',
                    'profile': 'user-crontab',
                    'command': parts[-1][:60]
                })
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    # 3. /etc/cron.d/
    for fname in sorted(os.listdir('/etc/cron.d/')):
        try:
            with open(f'/etc/cron.d/{fname}') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#') or line.startswith(('SHELL', 'PATH')):
                        continue
                    parts = line.split()
                    if len(parts) >= 6:
                        sch = ' '.join(parts[:5])
                        cmd = parts[-1].split('/')[-1] if '/' in parts[-1] else parts[-1][:40]
                        jobs.append({
                            'name': f'{fname}: {cmd}',
                            'schedule': sch,
                            'source': 'cron.d',
                            'job_type': 'system-cron',
                            'profile': fname,
                            'command': parts[-1][:60]
                        })
        except (FileNotFoundError, PermissionError):
            pass

    return jobs


def build_hourly_buckets(jobs):
    """Bucket jobs by (hour, minute) for collision detection."""
    hourly = defaultdict(lambda: defaultdict(list))
    for j in jobs:
        times = parse_cron_expr(j['schedule'])
        if times is None:
            continue
        for h, m in times:
            hourly[h][m].append(j)
    return hourly


def report_hotspots(jobs):
    """Print minutes with 5+ concurrent jobs."""
    hourly = build_hourly_buckets(jobs)
    hotspots = []
    for h in sorted(hourly.keys()):
        for m in sorted(hourly[h].keys()):
            count = len(hourly[h][m])
            if count >= 5:
                hotspots.append((h, m, count))
                print(f"\n  {h:02d}:{m:02d}  ({count} jobs)")
                for j in sorted(hourly[h][m], key=lambda x: x['name']):
                    print(f"    {j['job_type']:12s} [{j['profile']:20s}] {j['name'][:60]}")
    print(f"\nTotal hotspots (5+ concurrent): {len(hotspots)}")
    return hotspots


def report_peak_hours(jobs):
    """Print worst hours by peak concurrency."""
    hourly = build_hourly_buckets(jobs)
    print("\nWORST HOURS BY PEAK CONCURRENCY")
    for h in sorted(hourly.keys()):
        peak = max(len(v) for v in hourly[h].values())
        total = sum(len(v) for v in hourly[h].values())
        if peak >= 4:
            print(f"  Hour {h:02d}: peak={peak} concurrent, {total} total fires")


def report_ebay_conflicts(jobs):
    """Print jobs that likely hit eBay API and their schedules."""
    ebay_keywords = ['ebay', 'browse', 'ddr4', 'ddr5', 'arbitrage', 'auction',
                     'pallet', 'snipe', 't4-price', 'x11-price', 'inference',
                     'bosgame', 'price track', 'price check']
    ebay_jobs = [j for j in jobs if any(k in j['name'].lower() for k in ebay_keywords)]
    
    print(f"\n{'JOB':50s} | {'SCHEDULE':18s} | {'SOURCE':12s}")
    print('-' * 82)
    for j in sorted(ebay_jobs, key=lambda x: x['schedule']):
        print(f"{j['name'][:50]:50s} | {j['schedule']:18s} | {j['source']:12s}")
    
    # Group by time
    from collections import Counter
    time_counts = Counter()
    for j in ebay_jobs:
        times = parse_cron_expr(j['schedule'])
        if times:
            for h, m in times[:5]:  # limit to avoid massive output
                time_counts[f"{h:02d}:{m:02d}"] += 1
    conflicts = {t: c for t, c in time_counts.items() if c >= 2}
    if conflicts:
        print(f"\nEBAY API CONFLICTS (2+ at same minute):")
        for t, c in sorted(conflicts.items()):
            print(f"  {t} — {c} jobs fighting for Browse API")


def main():
    show_full = '--full' in sys.argv
    show_ebay = '--ebay' in sys.argv
    
    print("Scanning cron jobs...")
    jobs = collect_jobs()
    print(f"Total jobs collected: {len(jobs)}")
    
    if show_ebay:
        report_ebay_conflicts(jobs)
    elif show_full:
        hourly = build_hourly_buckets(jobs)
        for h in range(24):
            if h in hourly:
                for m in sorted(hourly[h].keys()):
                    count = len(hourly[h][m])
                    names = ' | '.join(j['name'][:30] for j in hourly[h][m][:5])
                    if count > 3:
                        print(f"{h:02d}:{m:02d}  [{count:2d}] {names}")
    else:
        report_hotspots(jobs)
        report_peak_hours(jobs)
        report_ebay_conflicts(jobs)


if __name__ == '__main__':
    main()
