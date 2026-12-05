Session: 2026-09-04 crypto-scout targeted cycle
Skill: crypto-scout (v1.8.3)
DB: people_unified

RESULTS:
- 10 new prospects inserted via targeted GitHub commit email harvest
- All 10/10 verified via JOIN query
- DB total crypto-scout: 2337 records (previously 2327)

PROSPECTS INSERTED (IDs 288596073–288596141):
1. Offshore Monero | offshoremonero@i2pmail.org
2. Nym Seddon | unseddd@shh.xyz
3. Michal Malicki | michal@arqma.com
4. Jason Rhinelander | jason@imaginary.ca
5. Jean Dudey | me@jeandudey.tech
6. Sumo Gr | sumogr@mail.com
7. Matyas Liptak | matyas@summitto.com
8. Jean-Michel DILLY | jm@dilly.me
9. Constance Beguier | constance@qed-it.com
10. Dmitry Demin | dmitry@qed-it.com

EXECUTION NOTES:
- Pre-flight: `rm -rf /tmp/cs_fresh_targeted` + terminate idle PG connections
- 60 target repos; 59 cloned successfully (1: galacticcouncil/galacticcouncil = 404)
- 2464 valid candidates → email dedup → name collision check → name dedup → 10 selected
- Script: crypto_scout_targeted_cycle.py
- Verification: all 10/10 via `SELECT p.id, p.first_name, p.last_name, e.email FROM people.people p JOIN people.emails e ON p.id=e.person_id WHERE p.id=<ID>`

INSERT PATTERN (user-specified format, verified working):
  psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','crypto-scout',ARRAY['crypto'],'new');"
  psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;"
  psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','crypto-scout') ON CONFLICT DO NOTHING;"

CROSS-SOURCE DEDUP: Loaded 2,564,412 existing emails; 584 after email dedup; 395 after intra-dedup; 42 after name collision; 40 after name dedup within set.

PITFALLS AVOIDED:
- Stale TMP_DIR: pre-flight `rm -rf /tmp/cs_fresh_targeted` cleared directory from prior interrupted run
- Idle PG connections: terminated before batch inserts to avoid conn slot exhaustion
- Name collision: 42 already-in-DB devs caught (Jameson Lopp, Michael Saylor, etc.)
- Org/validator names: auto-filter via parse_author_name + is_email_valid guards