#!/usr/bin/env python3
"""Insert harvested blog-scout candidates into people_unified via psycopg2.

WHY psycopg2 OVER psql: parameterized queries sidestep every psql string-parsing
pitfall (RETURNING id multi-line output, -t -A flags, unicode/quote escaping —
e.g. "Solís", "Artūrs Kadiķis", "O'Connor"). Connects over the unix socket as
successbrian (peer auth, no password). psycopg2 ships in the people-discovery venv.

Fill in CANDIDATES from the hand-reviewed harvest.json, then run:
    python3 blog_scout_insert.py
"""
import psycopg2

# (first_name, last_name, email, repo) — already cleaned of company/institutional
# emails, pseudonyms, single-letter names, and honorific prefixes.
CANDIDATES = [
    ("First", "Last", "name@example.com", "org/repo"),
]

TAG = "blogger"
SOURCE = "blog-scout"

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
conn.autocommit = False
cur = conn.cursor()

inserted, name_dupes, email_dupes = [], [], []

for first, last, email, repo in CANDIDATES:
    # EMAIL-LEVEL dedup across ALL person_ids. people.emails has UNIQUE(person_id, email)
    # — NOT unique(email) — so the same email CAN sit on multiple people rows. ON CONFLICT
    # will NOT stop a cross-person email dupe. Must check explicitly.
    cur.execute("SELECT person_id FROM people.emails WHERE email = %s LIMIT 1", (email,))
    if cur.fetchone():
        email_dupes.append((first, last, email))
        continue
    # NAME-LEVEL dedup (case-insensitive).
    cur.execute(
        "SELECT id FROM people.people WHERE lower(first_name)=lower(%s) AND lower(last_name)=lower(%s) LIMIT 1",
        (first, last),
    )
    if cur.fetchone():
        name_dupes.append((first, last, email))
        continue
    cur.execute(
        "INSERT INTO people.people (first_name, last_name, source, tags, status) "
        "VALUES (%s, %s, %s, %s, %s) RETURNING id",
        (first, last, SOURCE, [TAG], "new"),  # psycopg2 maps a list -> text[]
    )
    pid = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, %s) "
        "ON CONFLICT (person_id, email) DO NOTHING",
        (pid, email, SOURCE),
    )
    inserted.append((pid, first, last, email, repo))

conn.commit()

print(f"INSERTED: {len(inserted)}")
for pid, first, last, email, repo in inserted:
    print(f"  {pid}\t{first} {last}\t{email}\t{repo}")
print(f"NAME DUPES: {len(name_dupes)}")
for first, last, email in name_dupes:
    print(f"  SKIP-NAME\t{first} {last}\t{email}")
print(f"EMAIL DUPES: {len(email_dupes)}")
for first, last, email in email_dupes:
    print(f"  SKIP-EMAIL\t{first} {last}\t{email}")

cur.close()
conn.close()
