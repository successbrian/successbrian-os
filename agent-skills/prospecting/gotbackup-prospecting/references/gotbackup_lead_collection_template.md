# Got Backup Lead Collection Template

This script collects new leads for Got Backup from the people_unified database using source and occupation patterns.

## Usage
Run as a cron job to append new leads to leads-found.md.

## Script
```python
import re
import psycopg2

def extract_existing_ids(filepath):
    ids = set()
    with open(filepath, 'r') as f:
        for line in f:
            m = re.search(r'\\|\\s+(\\d+)\\s+\\|', line)
            if m:
                ids.add(int(m.group(1)))
    return ids

def main():
    leads_file = '/home/successbrian/gotbackup-agent-output/leads-found.md'
    existing_ids = extract_existing_ids(leads_file)
    print(f"Existing IDs: {len(existing_ids)}")

    conn = psycopg2.connect(dbname='people_unified', user='successbrian')
    cur = conn.cursor()

    categories = [
        {
            'label': 'Nurse',
            'source_patterns': ['%npi%'],
            'occupation_patterns': ['%nurse%', '%rn%', '%lpn%', '%np%', '%nurse practitioner%', '%registered nurse%'],
            'profession': 'Healthcare Professional',
            'reason': "Healthcare professionals handle sensitive patient records, medical documentation, and compliance materials that require secure backup. As professionals often working across multiple settings, they may lack centralized backup for critical work files."
        },
        {
            'label': 'Teacher',
            'source_patterns': ['%plsas%', '%teacher%', '%educator%'],
            'occupation_patterns': ['%teacher%', '%educator%', '%instructor%', '%professor%', '%faculty%'],
            'profession': 'Educator',
            'reason': "Educators handle student records, lesson plans, and educational resources that are irreplaceable. As educators often working across multiple schools/districts, they may lack centralized backup for teaching materials and student data."
        },
        {
            'label': 'Pastor',
            'source_patterns': ['%church%', '%minister%', '%pastor%'],
            'occupation_patterns': ['%pastor%', '%minister%', '%clergy%', '%priest%', '%rabbi%', '%reverend%'],
            'profession': 'Pastor/Minister',
            'reason': "Pastors and ministry leaders handle sensitive counseling records, sermon preparations, and congregational data that are irreplaceable. As religious leaders often serving as independent contractors or volunteers, they typically lack employer IT safety nets for digital archives."
        },
        {
            'label': 'RealEstate',
            'source_patterns': ['%dre%', '%realtor%', '%broker%', '%agent%', '%property%'],
            'occupation_patterns': ['%real estate%', '%realtor%', '%broker%', '%agent%', '%property%'],
            'profession': 'Real Estate Agent',
            'reason': "Real estate agents handle client listings, contracts, financial documents, and personal data that are critical to their livelihood. As independent professionals, they often lack employer IT backup for business data."
        },
        {
            'label': 'SmallBiz',
            'source_patterns': ['%cslb%', '%contractor%', '%owner%', '%proprietor%', '%self-employed%', '%entrepreneur%', '%small business%'],
            'occupation_patterns': ['%owner%', '%proprietor%', '%self-employed%', '%entrepreneur%', '%small business%', '%contractor%'],
            'profession': 'Small Business Owner',
            'reason': "Small business owners handle client records, financial documents, and proprietary information that are critical to their livelihood. As independent professionals, they often lack employer IT backup for business data."
        }
    ]

    out_lines = []
    added = 0
    for cat in categories:
        if added >= 10:
            break
        source_conds = []
        for p in cat['source_patterns']:
            source_conds.append(f"source ILIKE '{p}'")
        occ_conds = []
        for p in cat['occupation_patterns']:
            occ_conds.append(f"occupation ILIKE '{p}'")
        where_parts = []
        if source_conds:
            where_parts.append('(' + ' OR '.join(source_conds) + ')')
        if occ_conds:
            where_parts.append('(' + ' OR '.join(occ_conds) + ')')
        where_clause = ' OR '.join(where_parts) if where_parts else '1=1'
        query = f"""
            SELECT id, first_name, last_name, occupation, city, state, source
            FROM people.people
            WHERE ({where_clause})
            LIMIT 20
        """
        try:
            cur.execute(query)
        except Exception as e:
            print(f"Query error for {cat['label']}: {e}")
            continue
        rows = cur.fetchall()
        for (pid, first, last, occ, city, state, src) in rows:
            if pid in existing_ids:
                continue
            full_name = f"{first} {last}".strip()
            profession = cat['profession']
            location = f"{city}, {state}" if city and state else (city or state or 'Unknown')
            reason = cat['reason']
            source_str = f"people_unified.people.people / {src}" if src else "people_unified.people.people / unknown"
            line = f"| {pid} | **{full_name}** | {profession} | {location} | {reason} | {source_str} |"
            out_lines.append(line)
            added += 1
            if added >= 10:
                break

    if added == 0:
        print("No new leads found")
    else:
        for line in out_lines:
            print(line)

if __name__ == '__main__':
    main()
```
```