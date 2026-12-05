#!/usr/bin/env python3
"""
NPI Dedup & Pipeline Insert — reusable for any city scout.

Usage:
  python3 scripts/npi-dedup-pipeline-insert.py <pipeline_name> <source_name>

Dependencies: psycopg2 (pre-installed on K11-Alpha)
"""
import sys, psycopg2, psycopg2.extras, subprocess

PGH = "/var/run/postgresql"; PGU = "successbrian"; PGD = "people_unified"

def pg(sql, timeout=30):
    r = subprocess.run(["psql","-h",PGH,"-U",PGU,"-d",PGD,"-t","-A","-c",sql],
        capture_output=True,text=True,timeout=timeout)
    return r.stdout.strip() if r.returncode == 0 else ""

def main(pipeline, source):
    print(f"Pipeline: {pipeline}  Source: {source}")
    ids = set(int(x) for x in pg(f"SELECT person_id FROM people.pipelines WHERE pipeline = '{pipeline}'").split('\n') if x.strip())
    print(f"Existing pipeline: {len(ids)}")
    conn = psycopg2.connect(host=PGH, user=PGU, dbname=PGD)
    cur = conn.cursor()
    cur.execute(f"SELECT id, city FROM people.people WHERE source = '{source}'")
    all_rows = cur.fetchall()
    new = [(r[0], r[1]) for r in all_rows if r[0] not in ids and r[1]]
    print(f"New to add: {len(new)}")
    if not new: print("DONE (nothing to do)"); return
    rows = [(pid, pipeline, 'suspect', city, 'GA') for pid, city in new]
    for i in range(0, len(rows), 200):
        batch = rows[i:i+200]
        try:
            psycopg2.extras.execute_values(cur,
                "INSERT INTO people.pipelines (person_id,pipeline,status,city,state) VALUES %s",
                batch, page_size=200)
            conn.commit()
        except:
            conn.rollback()
            print(f"Lock contention at batch {i} — deferring")
            break
    cur.execute(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{pipeline}'")
    print(f"Pipeline now: {cur.fetchone()[0]}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv)>1 else "oliabo_atlanta",
         sys.argv[2] if len(sys.argv)>2 else "npi_atlanta")
