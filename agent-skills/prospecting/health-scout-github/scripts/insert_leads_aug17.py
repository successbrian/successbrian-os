#!/usr/bin/env python3
"""Insert health-scout leads (Aug 17 residual #19) into people_unified.

One-shot. Safe to import/inspect — the insert loop is guarded behind
`if __name__ == '__main__':` so `ast`/`exec`/`import` cannot re-run it.
"""
import subprocess

PSQL = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified"]

def pg(args):
    r = subprocess.run(PSQL + args, capture_output=True, text=True, timeout=30)
    return r

# Each lead: (first, last, [emails], [tags])
LEADS = [
    ("Tony", "Chan", ["tony.chan@sciteline.com"], ["health", "blood-sugar"]),
    ("Mark", "LeBlanc", ["mleblanc@wheatoncollege.edu"], ["health", "blood-sugar"]),
    ("Alice", "Carr", ["alice-c@hotmail.co.uk"], ["health", "blood-sugar"]),
    ("Björn", "Lindh", ["bjorn.lindh@gmail.com"], ["health", "blood-sugar"]),
    ("Paul", "Dresch", ["paul.dresch@untereuerheim.com"], ["health", "diabetes"]),
    ("Tim", "Vigers", ["tvigers@uw.edu", "timothy.vigers@cuanschutz.edu"], ["health", "blood-sugar", "data-science"]),
    ("Janam", "Vaidya", ["janamvaidya080599@gmail.com"], ["health", "blood-sugar", "data-science"]),
    ("Daniel", "Elston", ["delstonds@outlook.com"], ["health", "blood-sugar"]),
    ("Alun", "Morgan", ["firebright@gmx.com"], ["health", "blood-sugar", "data-science"]),
    ("Carl", "Marshall", ["carl@cm13.net", "carl.marshall@oucs.ox.ac.uk"], ["health", "blood-sugar", "data-science"]),
]

def main():
    inserted = []
    for fn, ln, emails, tags in LEADS:
        tags_sql = "ARRAY[" + ",".join(f"'{t}'" for t in tags) + "]"
        sql = (f"INSERT INTO people.people (first_name,last_name,source,tags,status) "
               f"VALUES ('{fn}','{ln}','health-scout',{tags_sql},'new') RETURNING id;")
        r = pg(["-t", "-A", "-c", sql])
        pid = r.stdout.strip()
        if not pid.isdigit():
            r2 = pg(["-t", "-A", "-c",
                     f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' AND source='health-scout' ORDER BY id DESC LIMIT 1;"])
            pid = r2.stdout.strip()
        if not pid.isdigit():
            print(f"FAIL_INSERT {fn} {ln}: {r.stderr}")
            continue
        ems = []
        for e in emails:
            pg(["-c", f"INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'{e}','health-scout') ON CONFLICT DO NOTHING;"])
            ems.append(e)
        inserted.append((pid, fn, ln, ems))
        print(f"INSERTED {fn} {ln} (id={pid}) -> {', '.join(ems)}")

    print(f"\nTOTAL_INSERTED:{len(inserted)}")

if __name__ == "__main__":
    main()
