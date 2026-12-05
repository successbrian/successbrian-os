#!/usr/bin/env python3
"""
Batch Insert Template — Temp Table + COPY + INSERT
Run this script directly with leads data passed via stdin or file.

Usage:
  python3 batch_insert_template.py < leads.tsv
  python3 batch_insert_template.py --file leads.tsv
"""
import subprocess, sys, tempfile, os, argparse

# ---- Template SQL ----
SQL_TEMPLATE = """
BEGIN;
CREATE TEMP TABLE _new_leads (
    first_name text, last_name text, city text, state text,
    occupation text, email text, phone text, lead_score smallint
) ON COMMIT DROP;

\copy _new_leads FROM STDIN;

INSERT INTO people.people
    (first_name, last_name, source, sources, city, state, country,
     whatsapp, primary_email, lead_score,
     tags, deceased, extra_data, created_date, status, occupation)
SELECT
    n.first_name, n.last_name, 'nashville_search', ARRAY['nashville_search'],
    n.city, n.state, 'US',
    n.phone, n.email, n.lead_score,
    ARRAY['wellness','health','nashville_search'],
    false,
    jsonb_build_object('discovery_method','nashville_search','discovery_date',NOW()),
    NOW(), 'suspect', n.occupation
FROM _new_leads n
WHERE NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE LOWER(p.first_name) = LOWER(n.first_name)
      AND LOWER(p.last_name) = LOWER(n.last_name)
      AND LOWER(p.city) = LOWER(n.city)
      AND p.state = n.state
)
RETURNING id, first_name, last_name, city;

COMMIT;
"""

def run_batch_insert(copy_data, db="people_unified"):
    """Execute batch insert with COPY data via single psql session."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.sql', delete=False) as f:
        f.write(SQL_TEMPLATE)
        script_path = f.name
    
    try:
        proc = subprocess.Popen(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", db,
             "-v", "ON_ERROR_STOP=1", "-f", script_path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = proc.communicate(input=copy_data, timeout=300)
        return proc.returncode, stdout, stderr
    finally:
        os.unlink(script_path)

def parse_tsv_file(filepath):
    """Parse TSV file, validate format."""
    leads = []
    with open(filepath, 'r') as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split('\t')
            if len(parts) != 8:
                print(f"WARNING: Line {i} has {len(parts)} fields (expected 8): {line[:100]}", file=sys.stderr)
                continue
            leads.append({
                'first': parts[0], 'last': parts[1], 'city': parts[2], 'state': parts[3],
                'occupation': parts[4], 'email': parts[5], 'phone': parts[6], 'score': parts[7]
            })
    return leads

def format_copy_data(leads):
    """Format leads as tab-delimited COPY data."""
    lines = []
    for lead in leads:
        # Escape tabs, newlines, double quotes
        safe = lambda s: s.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ').replace('"', '""')
        lines.append(f"{safe(lead['first'])}\t{safe(lead['last'])}\t{safe(lead['city'])}\t{safe(lead['state'])}\t{safe(lead['occupation'])}\t{safe(lead['email'])}\t{safe(lead['phone'])}\t{lead['score']}")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Batch insert leads via temp table + COPY")
    parser.add_argument("--file", "-f", help="TSV file with leads (8 columns)")
    parser.add_argument("--db", default="people_unified", help="Database name")
    args = parser.parse_args()
    
    if args.file:
        leads = parse_tsv_file(args.file)
    else:
        # Read from stdin
        leads = []
        for i, line in enumerate(sys.stdin, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split('\t')
            if len(parts) != 8:
                print(f"WARNING: Line {i} has {len(parts)} fields (expected 8)", file=sys.stderr)
                continue
            leads.append({
                'first': parts[0], 'last': parts[1], 'city': parts[2], 'state': parts[3],
                'occupation': parts[4], 'email': parts[5], 'phone': parts[6], 'score': parts[7]
            })
    
    if not leads:
        print("No valid leads to insert", file=sys.stderr)
        return 1
    
    print(f"Inserting {len(leads)} leads...", file=sys.stderr)
    copy_data = format_copy_data(leads)
    
    rc, stdout, stderr = run_batch_insert(copy_data, args.db)
    
    if rc == 0:
        # Parse INSERT count
        insert_match = None
        for line in stdout.split('\n'):
            if line.startswith('INSERT 0 '):
                insert_match = line
                break
        
        if insert_match:
            count = insert_match.split()[2]
            print(f"✅ Inserted: {count}")
        else:
            print(f"✅ Completed (no INSERT count in output)")
            print(stdout[:500])
        
        # Show RETURNING output (person IDs)
        for line in stdout.split('\n'):
            if '|' in line and not line.startswith('CREATE') and not line.startswith('BEGIN'):
                parts = line.split('|')
                if len(parts) >= 4:
                    try:
                        pid = int(parts[0].strip())
                        print(f"  Linked person_id={pid}: {parts[1]} {parts[2]} ({parts[3]})")
                    except:
                        pass
        return 0
    else:
        print(f"❌ FAILED (rc={rc})", file=sys.stderr)
        print(stderr[:500], file=sys.stderr)
        return rc

if __name__ == "__main__":
    sys.exit(main())