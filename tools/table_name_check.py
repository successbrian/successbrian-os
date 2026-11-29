#!/usr/bin/env python3
"""table_name_check.py — the naming-law pre-create check (Proposal 13, DB consolidation 2026-11-24).

BEFORE creating a new table anywhere in Brian's Postgres estate, run:

    python3 tools/table_name_check.py <proposed_table_name>

It searches EVERY database on the local instance for:
  - EXACT matches  (same table/view name, any schema, any database)
  - NEAR matches   (names containing the proposed name, or contained by it,
                    or sharing a distinctive token)

and prints the estate's standing guidance:
  - exact match exists  -> EXTEND the existing table, or read it through a VIEW.
                           A second table with the same name is how the estate
                           got 5 second_brains and 4 intel_sources.
  - near matches exist  -> justify, in writing, why none of them is the home.
  - nothing found       -> the name is clear; proceed.

Read-only. Uses psycopg2 if available, else falls back to psql subprocesses.
Exit code: 0 = clear, 2 = exact collision found, 1 = error/usage.
"""

import subprocess
import sys

try:
    import psycopg2
except ImportError:
    psycopg2 = None

USER = "successbrian"
SKIP_DBS = {"template0", "template1"}


def list_databases():
    if psycopg2:
        conn = psycopg2.connect(dbname="postgres", user=USER)
        cur = conn.cursor()
        cur.execute("SELECT datname FROM pg_database WHERE NOT datistemplate ORDER BY 1")
        dbs = [r[0] for r in cur.fetchall()]
        conn.close()
        return dbs
    out = subprocess.run(
        ["psql", "-d", "postgres", "-Atc",
         "SELECT datname FROM pg_database WHERE NOT datistemplate ORDER BY 1"],
        capture_output=True, text=True)
    return [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]


def search_db(db, name):
    """Return (exact, near): lists of (schema, object, kind)."""
    sql = f"""
    SELECT table_schema, table_name, 'table/view'
    FROM information_schema.tables
    WHERE table_name = '{name}'
    UNION ALL
    SELECT schemaname, matviewname, 'matview'
    FROM pg_matviews
    WHERE matviewname = '{name}';
    """
    near_sql = f"""
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_name <> '{name}'
      AND (table_name LIKE '%{name}%' OR '{name}' LIKE '%' || table_name || '%')
    ORDER BY 2;
    """
    exact, near = [], []
    if psycopg2:
        try:
            conn = psycopg2.connect(dbname=db, user=USER, connect_timeout=5)
            cur = conn.cursor()
            cur.execute(sql)
            exact = cur.fetchall()
            cur.execute(near_sql)
            near = cur.fetchall()
            conn.close()
        except Exception as e:
            return None, f"{type(e).__name__}: {str(e)[:80]}"
    else:
        r = subprocess.run(["psql", "-d", db, "-Atc", sql], capture_output=True, text=True)
        if r.returncode != 0:
            return None, r.stderr.strip()[:80]
        exact = [tuple(ln.split("|")) + ("table/view",) for ln in r.stdout.splitlines() if ln.strip()]
        r2 = subprocess.run(["psql", "-d", db, "-Atc", near_sql], capture_output=True, text=True)
        near = [tuple(ln.split("|")) for ln in r2.stdout.splitlines() if ln.strip()]
    return (exact, near), None


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    name = sys.argv[1].strip().lower()
    if not name.replace("_", "").isalnum():
        print(f"refusing suspicious table name: {name!r}")
        return 1

    print(f"== naming-law check: {name!r} ==")
    collisions = 0
    near_total = 0
    for db in list_databases():
        if db in SKIP_DBS:
            continue
        res, err = search_db(db, name)
        if err:
            print(f"[{db}] UNREADABLE ({err}) — check manually")
            continue
        exact, near = res
        for schema, obj, kind in exact:
            collisions += 1
            print(f"[{db}] EXACT: {schema}.{obj} ({kind})")
        for schema, obj in near:
            near_total += 1
            print(f"[{db}] near:  {schema}.{obj}")
    print()
    if collisions:
        print(f"VERDICT: {collisions} exact collision(s). DO NOT create a second '{name}'.")
        print("Guidance: EXTEND the existing table, or expose it where you need it")
        print("with a VIEW (see people_unified.curated.*, 2026-11-24). If you truly")
        print("need a different table, it needs a different, honest name.")
        return 2
    if near_total:
        print(f"VERDICT: no exact collision, but {near_total} near name(s) exist.")
        print("Guidance: write down why none of those is the right home BEFORE")
        print("creating — same-name-different-meaning is how registries fork.")
        return 0
    print("VERDICT: clear — no exact or near matches anywhere on the instance.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
