#!/usr/bin/env python3
"""Stage 3: insert net-new people+emails from net_new.json into people_unified.

Reads /tmp/blogscout/net_new.json (from filter-dedupe.py). Inserts only candidates
with name_dupe=False AND email_dupe=False. Uses psycopg2 (system python3) + RETURNING
id — avoids the `psql -t -A` multi-line parsing pitfall.

Omits the id column so people.people.id's DEFAULT nextval() assigns it atomically
(no setval+nextval race with the concurrent msv_relative swarm).

Source/status are fixed: source='blog-scout', tags=['blogger'], status='new'.
"""
import json, re, psycopg2

net_new = json.load(open("/tmp/blogscout/net_new.json"))

# Curated per-session drops for any company/artifact names that slipped the filter.
drop_names = {
    "Learn Computer Academy",            # brand/org, not a person
    "Node Code Formatter",               # bot (formatter@1337z.ninja)
    "Unbiased Coder",                    # handle/brand, info@unbiased-coder.com
    "PariSh KhAn",                       # dup of "Parish Khan" (same email parish@artlist.io)
    "Mariusz Koziel'git config --global user.email mariusz.koziel85@gmail.come",  # corrupted git author name
    "Android Dev Notes",                 # brand/org (repo maintainer handle), awesomedevnotes@gmail.com
    "Self Learn Data Science",           # brand/handle, not a person (Round 11)
    "Sublime Balloon",                   # handle/brand, not a person (Round 11)
    "Ben Pryke",                         # dup of "Benjamin Pryke" (same email ninjakannon@hotmail.com)
    "Andreas Katzig",                    # role email github@photono.de (throwaway git-commit addr, Round 12)
    "Asc Ho",                            # dup of "Ascend Ho" (same email coderhs@foxmail.com)
    "Blottiere Paul",                    # dup of "Paul Blottiere" (same email blottiere.paul@gmail.com)
}
final = [c for c in net_new if c["name"] not in drop_names
         and not c["name_dupe"] and not c["email_dupe"]]

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
conn.autocommit = False
cur = conn.cursor()

# NOTE: people.people.id has DEFAULT nextval('people.people_id_seq') — omit the id
# column entirely so the DEFAULT assigns it atomically (avoids setval+nextval race
# with the concurrent msv_relative swarm).

inserted = []
for c in final:
    first = c["first"].strip()
    last = c["last"].strip()
    email = c["email"].strip()
    # last-minute email sanity
    if not re.search(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
        continue
    cur.execute(
        "INSERT INTO people.people (first_name, last_name, source, tags, status, created_date) "
        "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', now()) "
        "RETURNING id",
        (first, last))
    pid = cur.fetchone()[0]
    cur.execute(
        "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') "
        "ON CONFLICT DO NOTHING",
        (pid, email))
    inserted.append((pid, first, last, email, c["repos"]))

conn.commit()

# Backfill primary_email on people.people (was missing - causes NULL primary_email)
cur.execute("""
  UPDATE people.people p
  SET primary_email = e.email
  FROM people.emails e
  WHERE p.id = e.person_id
    AND p.source = 'blog-scout'
    AND p.id >= %s
    AND p.status = 'new'
    AND p.primary_email IS NULL;
""", (inserted[0][0],))
backfilled = cur.rowcount
print(f"Backfilled primary_email for {backfilled} prospects")

# verify
cur.execute("""
  SELECT p.id, p.first_name, p.last_name, e.email
  FROM people.people p JOIN people.emails e ON p.id = e.person_id
  WHERE p.source='blog-scout' AND p.id >= %s ORDER BY p.id;
""", (inserted[0][0],))
rows = cur.fetchall()
conn.close()

print(f"INSERTED {len(inserted)} net-new people+emails")
print("ID range:", inserted[0][0], "-", inserted[-1][0])
print()
for pid, f, l, e, repos in inserted:
    print(f"{pid} | {f} {l} | {e} | {repos}")
print()
print("VERIFY rows:", len(rows))
