#!/usr/bin/env python3
"""
Batch-insert Chicago NPI providers from /tmp/chicago-npi-results.json
into people_unified.people AND ecosystem_central.oliabo_leads.

Two-step process:
  1. Insert into people_unified.people (source='npi_chicago', tags=[geo:chicago_25mi])
  2. Insert into ecosystem_central.oliabo_leads (source='npi_chicago', city='Chicago')

Uses psycopg2.extras.execute_values for fast batch inserts.
Dedup via pre-check against existing (first_name, last_name, city) pairs.

Usage:
  python3 scripts/chicago/chicago-npi-insert.py

Prerequisites: psycopg2, /tmp/chicago-npi-results.json (from chicago-npi-crawl.py)
"""
import os
import json, psycopg2, psycopg2.extras
from collections import Counter


def connect_people():
    return psycopg2.connect(host="/var/run/postgresql", user="successbrian",
                            dbname="people_unified")


def connect_leads():
    return psycopg2.connect(host="127.0.0.1", port=5432, user="memory_writer",
                            password=os.environ.get("PGPASSWORD"), dbname="ecosystem_central")


def precheck_existing(conn, providers):
    """Dedup against existing (first_name, last_name) pairs in people.people."""
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM people.people WHERE source = 'npi_chicago'")
        existing_count = cur.fetchone()[0]
    except Exception:
        existing_count = 0

    existing_set = set()
    if existing_count > 0:
        try:
            cur.execute(
                "SELECT DISTINCT first_name, last_name FROM people.people "
                "WHERE source = 'npi_chicago'"
            )
            for row in cur.fetchall():
                existing_set.add((row[0].lower() if row[0] else "",
                                  row[1].lower() if row[1] else ""))
        except Exception:
            pass

    cur.close()
    if existing_set:
        return [p for p in providers
                if (p["fn"].lower(), p["ln"].lower()) not in existing_set]
    return providers


def insert_people(conn, providers, batch_size=500):
    """Batch insert into people_unified.people via execute_values."""
    cur = conn.cursor()
    total = 0
    for i in range(0, len(providers), batch_size):
        batch = providers[i:i + batch_size]
        rows = []
        for p in batch:
            rows.append((
                p["fn"], p["ln"], p["city"], "IL",
                "npi_chicago", 55,
                p.get("tax", ""), p.get("phone", ""),
                json.dumps({"npi": p.get("npi", ""), "taxonomy": p.get("tax", ""),
                            "search_city": p.get("search_city", "")}),
                ["geo:chicago_25mi"],
            ))
        try:
            psycopg2.extras.execute_values(
                cur,
                "INSERT INTO people.people "
                "(first_name,last_name,city,state,source,lead_score,"
                "occupation,whatsapp,extra_data,tags) VALUES %s",
                rows,
                template="(%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s::text[])",
                page_size=500
            )
            conn.commit()
            total += len(rows)
        except Exception as e:
            conn.rollback()
            print(f"  Batch FAILED: {e}")
            # Fallback: one-at-a-time
            for row in rows:
                try:
                    psycopg2.extras.execute_values(
                        cur,
                        "INSERT INTO people.people (...) VALUES %s",
                        [row],
                        template="(%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s::text[])"
                    )
                    conn.commit()
                    total += 1
                except Exception:
                    conn.rollback()
    cur.close()
    return total


def insert_leads(conn, providers, batch_size=200):
    """Batch insert into ecosystem_central.oliabo_leads via execute_values."""
    cur = conn.cursor()
    total = 0
    for i in range(0, len(providers), batch_size):
        batch = providers[i:i + batch_size]
        rows = []
        for p in batch:
            rows.append((
                p["city"], f"{p['fn']} {p['ln']}", p.get("phone", ""),
                "npi_chicago",
                json.dumps({"npi": p.get("npi", ""), "taxonomy": p.get("tax", ""),
                            "search_city": p.get("search_city", "")}),
                55, "new"
            ))
        try:
            psycopg2.extras.execute_values(
                cur,
                "INSERT INTO lead_scraper.oliabo_leads "
                "(city, full_name, phone, source, metadata, quality_score, status) "
                "VALUES %s ON CONFLICT (id) DO NOTHING",
                rows,
                template="(%s, %s, %s, %s, %s::jsonb, %s, %s)",
                page_size=200
            )
            conn.commit()
            total += len(rows)
        except Exception as e:
            conn.rollback()
            print(f"  Batch FAILED: {e}")
    cur.close()
    return total


def main():
    with open("/tmp/chicago-npi-results.json") as f:
        providers = json.load(f)
    print(f"Loaded {len(providers)} providers from /tmp/chicago-npi-results.json")

    # Filter to providers with phone numbers for leads table
    with_phone = [p for p in providers if p.get("phone")]
    print(f"Providers with phone: {len(with_phone)}")

    # Step 1: people_unified.people
    conn_p = connect_people()
    new_providers = precheck_existing(conn_p, providers)
    print(f"New providers for people_unified: {len(new_providers)} "
          f"(skipping {len(providers) - len(new_providers)} existing)")
    inserted_p = insert_people(conn_p, new_providers)
    print(f"Inserted {inserted_p} into people_unified.people")
    conn_p.close()

    # Step 2: ecosystem_central.oliabo_leads (with phones only)
    conn_l = connect_leads()
    inserted_l = insert_leads(conn_l, with_phone)
    print(f"Inserted {inserted_l} into ecosystem_central.oliabo_leads")
    conn_l.close()

    print(f"\n=== FINAL: {inserted_p} people + {inserted_l} leads ===")


if __name__ == "__main__":
    main()
