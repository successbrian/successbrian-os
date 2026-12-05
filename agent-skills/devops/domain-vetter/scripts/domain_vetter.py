#!/usr/bin/env python3
"""
Domain Vetting System — Score, rank, and track blog domain candidates.
Usage:
    python3 domain_vetter.py add <domain> <niche> [--keyword X] [--notes Y]
    python3 domain_vetter.py score <domain_id|"all">
    python3 domain_vetter.py list [--status X] [--niche Y] [--limit N]
    python3 domain_vetter.py compare <id1> <id2> [id3...]
    python3 domain_vetter.py vet <domain> <niche>  # full intake workflow
    python3 domain_vetter.py update <id> --field value
    python3 domain_vetter.py reject <id> [--reason "..."]
"""

import argparse
import json
import math
import os
import subprocess
import sys
from datetime import datetime

# ── Database connection ──────────────────────────────────────────────────────
DB_HOST = "/var/run/postgresql"
DB_USER = "successbrian"
DB_NAME = "altair"

def pg(query, timeout=30):
    """Run a query and return stdout stripped, or empty string on error."""
    try:
        r = subprocess.run(
            ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME,
             "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=timeout,
            env={**os.environ, "PGPASSWORD": ""}
        )
        if r.returncode != 0:
            print(f"  [DB ERR] {r.stderr.strip()[:200]}", file=sys.stderr)
            return ""
        return r.stdout.strip()
    except Exception as e:
        print(f"  [DB EXCEPTION] {e}", file=sys.stderr)
        return ""

def pg_rows(query, timeout=30):
    """Run query, return list of row dicts.
    Uses -A -F '|' WITHOUT -t: header line, data lines, (N rows) count line.
    No dashes separator in unaligned mode."""
    try:
        r = subprocess.run(
            ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME,
             "-A", "-F", "|", "-c", query],
            capture_output=True, text=True, timeout=timeout,
            env={**os.environ, "PGPASSWORD": ""}
        )
        if r.returncode != 0:
            print(f"  [DB ERR] {r.stderr.strip()[:200]}", file=sys.stderr)
            return []
        raw = r.stdout.strip()
        if not raw:
            return []
        lines = raw.split("\n")
        # Format: header_line | data_lines... | count_line
        # e.g.: "id|name\n1|foo\n(1 row)"
        if len(lines) < 2:
            return []
        cols = [c.strip() for c in lines[0].split("|")]
        rows = []
        for line in lines[1:]:  # skip header
            line = line.strip()
            if not line or line.startswith("("):
                break  # skip "(N rows)" count line
            vals = line.split("|")
            if len(vals) == len(cols):
                rows.append(dict(zip(cols, vals)))
        return rows
    except Exception as e:
        print(f"  [DB EXCEPTION] {e}", file=sys.stderr)
        return []

# ── Scoring Engine ───────────────────────────────────────────────────────────

# TLD value bonuses
TLD_BONUS = {
    '.com': 1.5,
    '.org': 0.8,
    '.net': 0.6,
    '.io': 0.9,
    '.co': 0.5,
    '.blog': 0.3,
    '.info': 0.1,
    '.xyz': 0.0,
}

def domain_length_score(domain):
    """Shorter domains score higher. Max at 6 chars, floor at 20+."""
    length = len(domain.split('.')[0])
    if length <= 6:
        return 10
    elif length <= 10:
        return 8
    elif length <= 14:
        return 5
    elif length <= 18:
        return 3
    else:
        return 1

def domain_memorability(domain):
    """Check for hyphens, numbers, weird patterns that hurt memorability."""
    name = domain.split('.')[0]
    score = 10
    if '-' in name:
        score -= 3
    if any(c.isdigit() for c in name):
        score -= 2
    # Penalize consonant clusters
    import re
    clusters = re.findall(r'[bcdfghjklmnpqrstvwxyz]{4,}', name.lower())
    score -= len(clusters)
    # Bonus for pronounceable alternating patterns
    if re.search(r'[aeiou]', name) and len(name) <= 12:
        score += 1
    return max(1, min(10, score))

def compute_weighted_score(row):
    """
    Compute composite score from all dimensions.
    Weights:
        SEO:      35% (search volume + inverse competition + CPC factor)
        Brand:    25% (brandability + length + memorability + TLD bonus)
        Monetize: 25% (monetization_score)
        Content:  15% (content_fit_score)
    """
    scores = {}

    # ── SEO Component (0-10) ──
    sv = int(row.get('search_volume') or 0)
    comp = int(row.get('competition_level') or 5)
    cpc = float(row.get('cpc') or 0)

    # Search volume on log scale: 10→1, 100→3, 1000→5, 10000→7, 100000→10
    if sv > 0:
        sv_score = min(10, max(1, math.log10(sv) * 2))
    else:
        sv_score = 1  # unknown = worst

    # Lower competition = higher score
    comp_score = max(1, 11 - comp)

    # CPC as signal: >$5 = 10, $1-5 = 7, <$1 = 4, $0 = 2
    if cpc > 5:
        cpc_score = 10
    elif cpc > 1:
        cpc_score = 7
    elif cpc > 0:
        cpc_score = 4
    else:
        cpc_score = 2

    seo_composite = (sv_score * 0.5) + (comp_score * 0.3) + (cpc_score * 0.2)
    scores['seo_composite'] = round(seo_composite, 2)

    # ── Brand Component (0-10) ──
    domain = row.get('domain_name', '')
    tld = row.get('tld', '.com')
    brandability = int(row.get('brandability') or 5)

    length_s = domain_length_score(domain)
    memory_s = domain_memorability(domain)
    tld_bonus = TLD_BONUS.get(tld, 0.3)

    brand_composite = (brandability * 0.4) + (length_s * 0.3) + (memory_s * 0.2) + (tld_bonus * 0.1)
    scores['brand_composite'] = round(brand_composite, 2)

    # ── Monetization (0-10) ──
    mon_score = int(row.get('monetization_score') or 5)
    scores['monetization'] = mon_score

    # ── Content Fit (0-10) ──
    content_score = int(row.get('content_fit_score') or 5)
    scores['content_fit'] = content_score

    # ── Weighted Total ──
    total = (seo_composite * 0.35) + (brand_composite * 0.25) + (mon_score * 0.25) + (content_score * 0.15)
    scores['weighted_total'] = round(total, 2)

    return scores

# ── Quick Estimate (no DB required) ──

def quick_score(domain, niche, keyword=None):
    """Generate initial scores without SEO data — for the 'add' flow."""
    tld = '.' + domain.split('.')[-1] if '.' in domain else '.com'
    scores = compute_weighted_score({
        'domain_name': domain,
        'tld': tld,
        'search_volume': 0,
        'competition_level': 5,
        'cpc': 0,
        'brandability': domain_memorability(domain),
        'monetization_score': 5,
        'content_fit_score': 5,
    })
    # Estimate niche-based monetization
    high_value_niches = ['finance', 'insurance', 'legal', 'real estate', 'crypto', 'saas', 'health', 'loans']
    medium_value_niches = ['fitness', 'food', 'travel', 'education', 'tech', 'parenting', 'diy']
    niche_lower = niche.lower()
    if any(n in niche_lower for n in high_value_niches):
        scores['monetization'] = 8
    elif any(n in niche_lower for n in medium_value_niches):
        scores['monetization'] = 6
    scores['weighted_total'] = round(
        scores['seo_composite'] * 0.35 +
        scores['brand_composite'] * 0.25 +
        scores['monetization'] * 0.25 +
        scores['content_fit'] * 0.15, 2
    )
    return scores

# ── Commands ─────────────────────────────────────────────────────────────────

def cmd_add(args):
    """Add a new domain idea with quick scoring."""
    domain = args.domain.lower().strip()
    tld = '.' + domain.split('.')[-1] if '.' in domain else '.com'
    name = domain.split('.')[0]

    # Check for duplicate
    existing = pg(f"SELECT id FROM public.domain_ideas WHERE LOWER(domain_name) = '{domain}' AND tld = '{tld}'")
    if existing:
        print(f"  ⚠ Domain already tracked: id={existing}")
        return

    scores = quick_score(domain, args.niche, args.keyword)
    quick_estimate = scores['weighted_total']

    # Determine bracket
    if quick_estimate >= 7.5:
        bracket = "🔥 STRONG — fast-track this"
    elif quick_estimate >= 5.5:
        bracket = "⚡ WORTH RESEARCHING"
    elif quick_estimate >= 3.5:
        bracket = "🤷 BORDERLINE — needs SEO data"
    else:
        bracket = "❄ WEAK — probably skip"

    kw = args.keyword or name.replace('-', ' ')
    notes = args.notes or ''

    query = f"""
        INSERT INTO public.domain_ideas
            (domain_name, tld, niche_category, primary_keyword,
             brandability, monetization_score, content_fit_score,
             weighted_score, score_breakdown, content_angle, notes, status)
        VALUES
            ('{domain}', '{tld}', '{args.niche}', '{kw}',
             {domain_memorability(domain)}, {scores['monetization']}, {scores['content_fit']},
             {scores['weighted_total']}, '{json.dumps(scores)}'::jsonb,
             '{args.niche} — {kw}', '{notes}', 'idea')
        RETURNING id;
    """
    result = pg(query)
    if result:
        print(f"\n  ✅ Domain #{result} added: {domain}")
        print(f"  📊 Quick Score: {quick_estimate}/10 — {bracket}")
        print(f"  📂 Niche: {args.niche}")
        print(f"  🔑 Keyword: {kw}")
        print(f"\n  Breakdown: SEO={scores['seo_composite']} | Brand={scores['brand_composite']} | Monetize={scores['monetization']} | Content={scores['content_fit']}")
        print(f"\n  Next: python3 domain_vetter.py research {result}")


def cmd_score(args):
    """Re-score one or all domains."""
    if args.target == "all":
        rows = pg_rows("SELECT * FROM public.domain_ideas WHERE status != 'rejected'")
    else:
        rows = pg_rows(f"SELECT * FROM public.domain_ideas WHERE id = {args.target}")

    if not rows:
        print("  No domains found to score.")
        return

    for row in rows:
        scores = compute_weighted_score(row)
        pg(f"""
            UPDATE public.domain_ideas
            SET weighted_score = {scores['weighted_total']},
                score_breakdown = '{json.dumps(scores)}'::jsonb,
                updated_at = now()
            WHERE id = {row['id']}
        """)
        print(f"  #{row['id']} {row['domain_name']}: {scores['weighted_total']}/10  (was {row.get('weighted_score','?')})")

    print(f"\n  ✅ Scored {len(rows)} domain(s).")


def cmd_list(args):
    """List ranked domains."""
    filters = ["status != 'rejected'"]
    if args.status:
        filters.append(f"status = '{args.status}'")
    if args.niche:
        filters.append(f"niche_category ILIKE '%{args.niche}%'")
    where = " AND ".join(filters)
    limit = f"LIMIT {args.limit}" if args.limit else ""

    rows = pg_rows(f"""
        SELECT id, domain_name, tld, niche_category, weighted_score, status,
               brandability, seo_potential, monetization_score,
               search_volume, competition_level, available,
               estimated_cost AS cost,
               to_char(created_at, 'MM-DD') AS added
        FROM public.domain_leaderboard
        WHERE {where}
        ORDER BY weighted_score DESC NULLS LAST
        {limit}
    """)

    if not rows:
        print("  No domains found.")
        return

    # Pretty table
    header = f"{'#':>4} {'Score':>5} {'Domain':<30} {'TLD':>5} {'Niche':<18} {'Status':<12} {'Cost':>7}"
    print(f"\n{header}")
    print("-" * len(header))
    for r in rows:
        score = float(r['weighted_score']) if r['weighted_score'] else 0
        star = "⭐" if score >= 7.5 else ("✦" if score >= 5.5 else "·")
        cost = f"${float(r['cost']):.0f}" if r['cost'] and float(r['cost']) > 0 else "-"
        domain = r['domain_name'][:29]
        niche = (r['niche_category'] or '')[:17]
        print(f"{star} {r['id']:>2} {score:>4.1f} {domain:<30} {r['tld']:<5} {niche:<18} {r['status']:<12} {cost:>7}")

    print(f"\n  {len(rows)} domains | ⭐ = strong (7.5+)  ✦ = worth researching (5.5+)  · = borderline")


def cmd_research(args):
    """Mark a domain for research, update SEO estimates."""
    row = pg_rows(f"SELECT * FROM public.domain_ideas WHERE id = {args.id}")
    if not row:
        print(f"  ❌ Domain #{args.id} not found.")
        return
    r = row[0]

    print(f"\n  🔍 Researching: {r['domain_name']} ({r['niche_category']})")
    print(f"  📝 Primary keyword: {r['primary_keyword']}")
    print(f"  📊 Current estimate: {r.get('weighted_score', '?')}/10")
    print(f"\n  ── Enter research data (press Enter to skip) ──")

    # Prompt for SEO data
    sv = input(f"  Monthly search volume [{r.get('search_volume','?')}]: ").strip()
    comp = input(f"  Competition level 1-10 (1=low) [{r.get('competition_level','?')}]: ").strip()
    cpc = input(f"  Avg CPC [$0.00]: ").strip()
    avail = input(f"  Available to register? (y/n/?) [{r.get('available','?')}]: ").strip().lower()
    brand = input(f"  Brandability 1-10 [{r.get('brandability','5')}]: ").strip()
    mon = input(f"  Monetization potential 1-10 [{r.get('monetization_score','5')}]: ").strip()
    content = input(f"  Content fit 1-10 [{r.get('content_fit_score','5')}]: ").strip()
    reg_price = input(f"  Registration price [$]: ").strip()
    premium = input(f"  Premium/aftermarket price [$]: ").strip()
    notes = input(f"  Research notes: ").strip()

    # Build update
    updates = ["status = 'researching'", "researched_at = now()"]
    if sv:
        updates.append(f"search_volume = {sv}")
    if comp:
        updates.append(f"competition_level = {comp}")
    if cpc:
        updates.append(f"cpc = {cpc}")
    if avail == 'y':
        updates.append("available = true")
    elif avail == 'n':
        updates.append("available = false")
    if brand:
        updates.append(f"brandability = {brand}")
    if mon:
        updates.append(f"monetization_score = {mon}")
    if content:
        updates.append(f"content_fit_score = {content}")
    if reg_price:
        updates.append(f"registration_price = {reg_price}")
    if premium:
        updates.append(f"premium_price = {premium}")
    if notes:
        existing_notes = r.get('notes', '') or ''
        updates.append(f"notes = '{existing_notes}\n[{datetime.now():%Y-%m-%d}] {notes}'")

    pg(f"UPDATE public.domain_ideas SET {', '.join(updates)} WHERE id = {args.id}")

    # Re-score
    cmd_score(argparse.Namespace(target=str(args.id)))
    print(f"\n  ✅ Domain #{args.id} research saved. Use 'list' to see updated ranking.")


def cmd_compare(args):
    """Compare domains side by side."""
    ids = [args.id1, args.id2] + (args.others or [])
    rows = pg_rows(f"""
        SELECT *, COALESCE(premium_price, registration_price, 0::numeric) AS cost
        FROM public.domain_ideas
        WHERE id IN ({','.join(map(str, ids))})
        ORDER BY weighted_score DESC NULLS LAST
    """)

    if len(rows) < 2:
        print("  Need at least 2 domains to compare.")
        return

    print(f"\n{'='*90}")
    print(f"{'Metric':<24}", end="")
    for r in rows:
        print(f" {r['domain_name']:<20}", end="")
    print()
    print(f"{'-'*24}", end="")
    for _ in rows:
        print(f" {'-'*20}", end="")
    print()

    metrics = [
        ('Weighted Score', 'weighted_score'),
        ('Brandability', 'brandability'),
        ('SEO Potential', 'seo_potential'),
        ('Monetization', 'monetization_score'),
        ('Content Fit', 'content_fit_score'),
        ('Search Volume', 'search_volume'),
        ('Competition', 'competition_level'),
        ('CPC', 'cpc'),
        ('Available', 'available'),
        ('Est. Cost', 'cost'),
        ('Niche', 'niche_category'),
        ('Status', 'status'),
    ]
    for label, key in metrics:
        print(f"{label:<24}", end="")
        for r in rows:
            if key == 'cost':
                val = f"${float(r.get('premium_price') or r.get('registration_price') or 0):.0f}"
            elif key == 'available':
                val = {True: '✅ Yes', False: '❌ No', None: '?'}.get(r.get(key), '?')
            elif key in ('search_volume', 'competition_level'):
                val = str(r.get(key) or '?')
            elif key in ('weighted_score', 'cpc'):
                v = r.get(key)
                val = f"{float(v):.1f}" if v else '?'
            else:
                val = str(r.get(key) or '?')[:19]
            print(f" {val:<20}", end="")
        print()

    print(f"{'='*90}")


def cmd_vet(args):
    """Full intake: add + quick score + prompt to research."""
    cmd_add(args)
    print(f"\n  ── To fully vet this domain, run: ──")
    print(f"  python3 domain_vetter.py research <id>   # add SEO data")
    print(f"  python3 domain_vetter.py score <id>       # recompute score")


def cmd_reject(args):
    """Reject a domain with reason."""
    reason = args.reason or 'No reason given'
    pg(f"""
        UPDATE public.domain_ideas
        SET status = 'rejected',
            notes = COALESCE(notes || '\n', '') || '[{datetime.now():%Y-%m-%d}] REJECTED: {reason}',
            updated_at = now()
        WHERE id = {args.id}
    """)
    print(f"  ❌ Domain #{args.id} rejected: {reason}")


def cmd_update(args):
    """Update a field on a domain."""
    valid_fields = [
        'niche_category', 'primary_keyword', 'search_volume', 'competition_level',
        'cpc', 'available', 'registrar', 'registration_price', 'premium_price',
        'brandability', 'seo_potential', 'monetization_score', 'content_fit_score',
        'content_angle', 'competitor_count', 'status', 'notes'
    ]
    updates = []
    for field in valid_fields:
        val = getattr(args, field, None)
        if val is not None:
            if field in ('search_volume', 'competition_level', 'brandability',
                         'seo_potential', 'monetization_score', 'content_fit_score',
                         'competitor_count'):
                updates.append(f"{field} = {int(val)}")
            elif field in ('cpc', 'registration_price', 'premium_price'):
                updates.append(f"{field} = {float(val)}")
            elif field == 'available':
                updates.append(f"available = {'true' if val.lower() == 'true' else 'false'}")
            else:
                updates.append(f"{field} = '{val}'")

    if not updates:
        print("  No valid fields to update.")
        return

    pg(f"UPDATE public.domain_ideas SET {', '.join(updates)} WHERE id = {args.id}")
    print(f"  ✅ Domain #{args.id} updated.")
    # Auto re-score
    cmd_score(argparse.Namespace(target=str(args.id)))


# ── CLI ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Domain Vetting System")
    sub = parser.add_subparsers(dest="command")

    # add
    p_add = sub.add_parser("add", help="Add a domain idea")
    p_add.add_argument("domain", help="Domain name (e.g., fridleyhomes.com)")
    p_add.add_argument("niche", help="Niche/category (e.g., 'real estate')")
    p_add.add_argument("--keyword", "-k", help="Primary SEO keyword")
    p_add.add_argument("--notes", "-n", help="Initial notes")

    # score
    p_score = sub.add_parser("score", help="Re-score domain(s)")
    p_score.add_argument("target", help="Domain ID or 'all'")

    # list
    p_list = sub.add_parser("list", help="List ranked domains")
    p_list.add_argument("--status", "-s", help="Filter by status")
    p_list.add_argument("--niche", "-c", help="Filter by niche")
    p_list.add_argument("--limit", "-n", type=int, help="Max results")

    # research
    p_research = sub.add_parser("research", help="Research a domain (interactive)")
    p_research.add_argument("id", type=int, help="Domain ID")

    # compare
    p_comp = sub.add_parser("compare", help="Compare domains side by side")
    p_comp.add_argument("id1", type=int)
    p_comp.add_argument("id2", type=int)
    p_comp.add_argument("others", nargs="*", type=int, help="Additional domain IDs")

    # vet (add + research prompt)
    p_vet = sub.add_parser("vet", help="Full intake workflow")
    p_vet.add_argument("domain", help="Domain name")
    p_vet.add_argument("niche", help="Niche/category")
    p_vet.add_argument("--keyword", "-k", help="Primary SEO keyword")
    p_vet.add_argument("--notes", "-n", help="Initial notes")

    # reject
    p_reject = sub.add_parser("reject", help="Reject a domain")
    p_reject.add_argument("id", type=int)
    p_reject.add_argument("--reason", "-r", help="Reason for rejection")

    # update
    p_update = sub.add_parser("update", help="Update domain fields")
    p_update.add_argument("id", type=int)
    for f in ['niche_category', 'primary_keyword', 'search_volume', 'competition_level',
              'cpc', 'available', 'registrar', 'registration_price', 'premium_price',
              'brandability', 'seo_potential', 'monetization_score', 'content_fit_score',
              'content_angle', 'competitor_count', 'status', 'notes']:
        p_update.add_argument(f"--{f}", help=f"Set {f}")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    commands = {
        'add': cmd_add,
        'score': cmd_score,
        'list': cmd_list,
        'research': cmd_research,
        'compare': cmd_compare,
        'vet': cmd_vet,
        'reject': cmd_reject,
        'update': cmd_update,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
