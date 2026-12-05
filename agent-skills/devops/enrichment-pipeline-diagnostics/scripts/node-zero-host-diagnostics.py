#!/usr/bin/env python3
"""
Node Zero host‑based diagnostics for pipelines that report into central SBOS.

Resolves the "localhost mystery" where scripts run on Node Zero but `hostname` and
`/etc/hosts` mapping may confuse remote connections.

Use when a monitor or connector lives on Node Zero (srv1485029) but connects to
source DBs elsewhere (e.g., people_unified on Node Zero), and you suspect the
"localhost" inside the Python script may be wrong.

Key steps:
1. Verify `hostname` inside container/VM — it should be srv1485029.
2. Check `/etc/hosts` mappings for srv1485029 and localhost.
3. Confirm `psql -h localhost` resolves to Node Zero.
4. If `localhost` points to 127.0.0.1 but source DB is on the Node Zero Tailscale IP,
   consider changing `localhost` to the Tailscale IP in the script.
5. Document the mapping and why it matters for future debugging.

Typical Node Zero configuration:
- hostname → srv1485029
- /etc/hosts → 100.118.196.66 -> srv1485029
- `localhost` may be mapped to 127.0.0.1 or to 100.118.196.66 (depends on setup)
- PostgreSQL on Node Zero listens on Tailscale IP (100.118.196.66), not on 127.0.0.1
- Connection string: host="100.118.196.66", port=5432, user=memory_writer

Docker/Container example: If running a Python process inside a container on Node Zero,
`localhost` refers to the container's localhost (127.0.0.1), not Node Zero's host.
In that case, use the Node Zero Tailscale IP or service name.
"""

def check_host_mappings():
    """
    Print current host mappings for debugging.
    """
    import subprocess
    import os

    # hostname
    try:
        result = subprocess.run(["hostname"], capture_output=True, text=True)
        print(f"hostname: {result.stdout.strip()}")
    except Exception as e:
        print(f"hostname error: {e}")

    # /etc/hosts
    print("\n/etc/hosts mappings:")
    try:
        with open("/etc/hosts", "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    # Highlight relevant entries
                    if "srv1485029" in line or "localhost" in line:
                        print(f"  {line}")
    except Exception as e:
        print(f"/etc/hosts error: {e}")

    # Check pg_hba.conf or postgresql.conf if present
    print("\nChecking PostgreSQL config (if present):")
    # Look for pg_hba.conf or postgresql.conf
    possible_paths = ["/etc/postgresql/16/main/pg_hba.conf",
                      "/etc/postgresql/15/main/pg_hba.conf",
                      "/var/lib/pgsql/data/pg_hba.conf"]
    for path in possible_paths:
        if os.path.exists(path):
            print(f"Found pg_hba.conf: {path}")
            break

    # Test connection to localhost
    print("\nTesting connection to localhost:5432")
    try:
        import psycopg2
        conn = psycopg2.connect(host="localhost", port=5432,
                                user="postgres", dbname="postgres",
                                connect_timeout=3)
        conn.close()
        print("  SUCCESS: Connected to localhost:5432")
    except Exception as e:
        print(f"  FAILED: {e}")
        print("  Note: This may be expected if PostgreSQL on Node Zero listens on Tailscale IP, not 127.0.0.1.")

    # Test connection to Node Zero Tailscale IP
    print("\nTesting connection to Node Zero Tailscale IP:5432")
    try:
        import psycopg2
        conn = psycopg2.connect(host="100.118.196.66", port=5432,
                                user="postgres", dbname="postgres",
                                connect_timeout=3)
        conn.close()
        print("  SUCCESS: Connected to 100.118.196.66:5432")
    except Exception as e:
        print(f"  FAILED: {e}")

def main():
    print("=== Node Zero Host Diagnostics ===")
    check_host_mappings()
    print("\n=== Key Insight ===")
    print("For Node Zero pipelines, scripts should use the Tailscale IP (100.118.196.66)")
    print("as the host, not localhost, unless the DB listens on 127.0.0.1.")
    print("Node Zero's hostname is srv1485029.")

if __name__ == "__main__":
    main()