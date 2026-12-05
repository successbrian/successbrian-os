#!/usr/bin/env python3
"""
SBOS VM Orchestrator — persistent per-bot VMs on the fleet via Proxmox API.

Implements the "persistent cloud computer" pattern (Grok Bot's killer feature)
self-hosted on SBOS hardware. Node Echo's Proxmox is the control plane; DL380s
and K11s are the compute targets.

One VM per bot = true isolation (fixes Grok Bot's shared-trust-boundary flaw).

Usage:
    sbos_vm.py init-db
    sbos_vm.py provision <bot> --profile browser [--target-node dl380-1] [--dry-run]
    sbos_vm.py attach <bot>
    sbos_vm.py snapshot <vm_id>
    sbos_vm.py restore <vm_id> --snapshot <snap_id>
    sbos_vm.py recycle [--ttl-hours 24] [--dry-run]
    sbos_vm.py list [--bot <name>]

Credentials (documented source: HashiCorp Vault `sbos/proxmox/api`):
    PROXMOX_HOST       default: https://node-echo:8006
    PROXMOX_USER       default: root@pam
    PROXMOX_PASSWORD   (required for live provisioning; omit for --dry-run)
    SBOS_DB_DSN        default: host=localhost dbname=ecosystem_central user=successbrian

Author: Altair / SuccessBrianOS
"""
import argparse
import json
import os
import random
import string
import sys
import time
import urllib.parse
from datetime import datetime, timezone

try:
    import psycopg2
    import psycopg2.extras
except ImportError:
    psycopg2 = None

try:
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except ImportError:
    requests = None


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

PROXMOX_HOST = os.environ.get("PROXMOX_HOST", "https://node-echo:8006")
PROXMOX_USER = os.environ.get("PROXMOX_USER", "root@pam")
PROXMOX_PASSWORD = os.environ.get("PROXMOX_PASSWORD", "")
DB_DSN = os.environ.get("SBOS_DB_DSN", "host=localhost dbname=ecosystem_central user=successbrian")

PROFILES = {
    "light":   {"ram_mb": 2048,  "cores": 1, "disk_gb": 10, "gpu": False, "desc": "CLI-only bots (cron, API, A2A)"},
    "browser": {"ram_mb": 4096,  "cores": 2, "disk_gb": 20, "gpu": False, "desc": "Playwright + persistent Chrome"},
    "heavy":   {"ram_mb": 8192,  "cores": 4, "disk_gb": 50, "gpu": True,  "desc": "GPU-accelerated (local inference)"},
}

# Node selection hint (matches references/fleet-capacity.md). Operator can
# override with --target-node. Node Echo is the orchestrator, NOT a compute target.
NODE_PREFERENCE = ["dl380-1", "dl380-2", "k11-alpha", "k11-bravo", "aoostar24-680m-a", "aoostar24-680m-b"]


# ---------------------------------------------------------------------------
# Database layer
# ---------------------------------------------------------------------------

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS public.sbos_vm_pool (
    vm_id TEXT PRIMARY KEY,
    bot_name TEXT NOT NULL,
    target_node TEXT NOT NULL,
    profile TEXT NOT NULL CHECK (profile IN ('light','browser','heavy')),
    proxmox_vmid INTEGER,
    endpoint TEXT,
    workspace_path TEXT DEFAULT '/workspace',
    status TEXT DEFAULT 'provisioning',
    snapshot_schedule TEXT DEFAULT 'daily',
    last_snapshot TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_used TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_sbos_vm_pool_bot ON public.sbos_vm_pool(bot_name);
CREATE INDEX IF NOT EXISTS idx_sbos_vm_pool_node ON public.sbos_vm_pool(target_node);
CREATE INDEX IF NOT EXISTS idx_sbos_vm_pool_status ON public.sbos_vm_pool(status);
"""


def get_db():
    if psycopg2 is None:
        raise RuntimeError("psycopg2 not installed. Run: pip install psycopg2-binary")
    conn = psycopg2.connect(DB_DSN)
    conn.autocommit = True
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(SCHEMA_SQL)
    conn.close()
    return True


def db_exec(sql, params=None):
    conn = get_db()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(sql, params or ())
    if cur.description:
        rows = cur.fetchall()
    else:
        rows = []
    conn.close()
    return rows


# ---------------------------------------------------------------------------
# Proxmox API client
# ---------------------------------------------------------------------------

class ProxmoxClient:
    def __init__(self, host=PROXMOX_HOST, user=PROXMOX_USER, password=PROXMOX_PASSWORD):
        self.host = host.rstrip("/")
        self.user = user
        self.password = password
        self.ticket = None
        self.csrf = None

    def _auth(self):
        if requests is None:
            raise RuntimeError("requests not installed. Run: pip install requests")
        r = requests.post(
            f"{self.host}/api2/json/access/ticket",
            data={"username": self.user, "password": self.password},
            verify=False,
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()["data"]
        self.ticket = data["ticket"]
        self.csrf = data["CSRFPreventionToken"]
        return self

    def _headers(self):
        return {
            "CSRFPreventionToken": self.csrf,
            "Cookie": f"PVEAuthCookie={self.ticket}",
        }

    def _url(self, path):
        return f"{self.host}/api2/json{path}"

    def list_nodes(self):
        r = requests.get(self._url("/nodes"), headers=self._headers(), verify=False, timeout=15)
        r.raise_for_status()
        return [n["node"] for n in r.json()["data"]]

    def next_vmid(self):
        r = requests.get(self._url("/cluster/nextid"), headers=self._headers(), verify=False, timeout=15)
        r.raise_for_status()
        return r.json()["data"]

    def create_vm(self, node, vmid, name, profile):
        p = PROFILES[profile]
        params = {
            "vmid": vmid,
            "name": name,
            "memory": p["ram_mb"],
            "cores": p["cores"],
            "scsihw": "virtio-scsi-pci",
            "net0": "virtio,bridge=vmbr0",
            "ostype": "l26",
            "scsi0": f"local-lvm:{p['disk_gb']}",
            "agent": 1,
            "onboot": 0,
            "description": f"SBOS bot VM — profile={profile} — managed by sbos_vm_orchestrator",
        }
        r = requests.post(
            self._url(f"/nodes/{node}/qemu"),
            data=params,
            headers=self._headers(),
            verify=False,
            timeout=30,
        )
        r.raise_for_status()
        return r.json()

    def start_vm(self, node, vmid):
        r = requests.post(
            self._url(f"/nodes/{node}/qemu/{vmid}/status/start"),
            headers=self._headers(),
            verify=False,
            timeout=30,
        )
        r.raise_for_status()
        return r.json()

    def snapshot(self, node, vmid, snapname):
        r = requests.post(
            self._url(f"/nodes/{node}/qemu/{vmid}/snapshot"),
            data={"snapname": snapname, "description": f"sbos auto snapshot {datetime.utcnow().isoformat()}"},
            headers=self._headers(),
            verify=False,
            timeout=60,
        )
        r.raise_for_status()
        return r.json()

    def rollback(self, node, vmid, snapname):
        r = requests.post(
            self._url(f"/nodes/{node}/qemu/{vmid}/snapshot/{urllib.parse.quote(snapname)}/rollback"),
            headers=self._headers(),
            verify=False,
            timeout=60,
        )
        r.raise_for_status()
        return r.json()

    def delete_vm(self, node, vmid):
        r = requests.delete(
            self._url(f"/nodes/{node}/qemu/{vmid}"),
            headers=self._headers(),
            verify=False,
            timeout=30,
        )
        r.raise_for_status()
        return r.json()


# ---------------------------------------------------------------------------
# Core operations
# ---------------------------------------------------------------------------

def _gen_vm_id(bot_name):
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"bot-{bot_name}-{suffix}"


def _pick_node(client, profile, explicit=None):
    if explicit:
        return explicit
    live = client.list_nodes() if client else []
    # Prefer fleet nodes in order, filtering to those actually in the cluster
    for node in NODE_PREFERENCE:
        if not live or node in live:
            return node
    return live[0] if live else "dl380-1"


def provision(bot_name, profile="browser", target_node=None, dry_run=False):
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile '{profile}'. Choose from {list(PROFILES)}")

    vm_id = _gen_vm_id(bot_name)
    client = None
    proxmox_vmid = None
    endpoint = None

    if dry_run:
        node = target_node or "dl380-1"
        endpoint = f"ssh://bot@{node}.tailnet"
        proxmox_vmid = None
    else:
        if not PROXMOX_PASSWORD:
            raise RuntimeError("PROXMOX_PASSWORD not set (Vault sbos/proxmox/api). Use --dry-run to test without live Proxmox.")
        client = ProxmoxClient()._auth()
        node = _pick_node(client, profile, target_node)
        proxmox_vmid = client.next_vmid()
        client.create_vm(node, proxmox_vmid, vm_id, profile)
        client.start_vm(node, proxmox_vmid)
        endpoint = f"ssh://bot@{node}.tailnet"

    # Persist to DB (always, even dry-run writes a record marked 'dry-run')
    init_db()
    db_exec(
        """
        INSERT INTO public.sbos_vm_pool
            (vm_id, bot_name, target_node, profile, proxmox_vmid, endpoint, status, metadata)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (vm_id) DO UPDATE SET
            target_node = EXCLUDED.target_node,
            profile = EXCLUDED.profile,
            endpoint = EXCLUDED.endpoint,
            status = EXCLUDED.status
        """,
        (
            vm_id, bot_name, node, profile, proxmox_vmid, endpoint,
            "dry-run" if dry_run else "provisioning",
            json.dumps({"dry_run": dry_run, "created_by": "sbos_vm_orchestrator"}),
        ),
    )

    return {
        "vm_id": vm_id,
        "bot_name": bot_name,
        "profile": profile,
        "target_node": node,
        "proxmox_vmid": proxmox_vmid,
        "endpoint": endpoint,
        "workspace_path": "/workspace",
        "dry_run": dry_run,
    }


def attach(bot_name):
    rows = db_exec(
        "SELECT * FROM public.sbos_vm_pool WHERE bot_name = %s ORDER BY created_at DESC LIMIT 1",
        (bot_name,),
    )
    if not rows:
        raise LookupError(f"No VM found for bot '{bot_name}'. Provision it first.")
    vm = rows[0]
    # Touch last_used
    db_exec("UPDATE public.sbos_vm_pool SET last_used = NOW() WHERE vm_id = %s", (vm["vm_id"],))
    node = vm["target_node"]
    return {
        "backend": "ssh",
        "host": f"{node}.tailnet",
        "user": "bot",
        "key_path": f"/home/successbrian/.ssh/bot_vm_keys/{vm['vm_id']}",
        "workdir": f"{vm['workspace_path']}/{vm['bot_name']}",
    }


def snapshot(vm_id):
    rows = db_exec("SELECT * FROM public.sbos_vm_pool WHERE vm_id = %s", (vm_id,))
    if not rows:
        raise LookupError(f"Unknown VM '{vm_id}'")
    vm = rows[0]
    if not vm["proxmox_vmid"]:
        raise RuntimeError(f"VM '{vm_id}' has no proxmox_vmid (was it dry-run?). Cannot snapshot.")
    snapname = f"auto-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    client = ProxmoxClient()._auth()
    client.snapshot(vm["target_node"], vm["proxmox_vmid"], snapname)
    db_exec(
        "UPDATE public.sbos_vm_pool SET last_snapshot = NOW(), metadata = metadata || %s WHERE vm_id = %s",
        (json.dumps({"last_snapshot_name": snapname}), vm_id),
    )
    return {"vm_id": vm_id, "snapshot": snapname, "status": "created"}


def restore(vm_id, snapname):
    rows = db_exec("SELECT * FROM public.sbos_vm_pool WHERE vm_id = %s", (vm_id,))
    if not rows:
        raise LookupError(f"Unknown VM '{vm_id}'")
    vm = rows[0]
    client = ProxmoxClient()._auth()
    client.rollback(vm["target_node"], vm["proxmox_vmid"], snapname)
    return {"vm_id": vm_id, "snapshot": snapname, "status": "rolled_back"}


def recycle(ttl_hours=24, dry_run=False):
    cutoff = f"NOW() - INTERVAL '{ttl_hours} hours'"
    rows = db_exec(
        f"""
        SELECT * FROM public.sbos_vm_pool
        WHERE status = 'idle' AND last_used < {cutoff}
        ORDER BY last_used ASC
        """
    )
    recycled = []
    for vm in rows:
        if not dry_run and vm["proxmox_vmid"]:
            client = ProxmoxClient()._auth()
            client.delete_vm(vm["target_node"], vm["proxmox_vmid"])
        db_exec(
            "UPDATE public.sbos_vm_pool SET status = %s WHERE vm_id = %s",
            ("recycled" if not dry_run else "idle", vm["vm_id"]),
        )
        recycled.append({"vm_id": vm["vm_id"], "bot_name": vm["bot_name"], "action": "recycled" if not dry_run else "would-recycle"})
    return recycled


def list_vms(bot_name=None):
    if bot_name:
        rows = db_exec("SELECT * FROM public.sbos_vm_pool WHERE bot_name = %s ORDER BY created_at DESC", (bot_name,))
    else:
        rows = db_exec("SELECT * FROM public.sbos_vm_pool ORDER BY created_at DESC")
    return rows


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="SBOS VM Orchestrator")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-db", help="Create sbos_vm_pool table (idempotent)")

    prov = sub.add_parser("provision", help="Provision a persistent bot VM")
    prov.add_argument("bot", help="Bot name")
    prov.add_argument("--profile", choices=list(PROFILES), default="browser")
    prov.add_argument("--target-node", default=None)
    prov.add_argument("--dry-run", action="store_true")

    att = sub.add_parser("attach", help="Return Hermes terminal backend config for a bot")
    att.add_argument("bot")

    snap = sub.add_parser("snapshot", help="Snapshot a VM")
    snap.add_argument("vm_id")

    rest = sub.add_parser("restore", help="Roll back a VM to a snapshot")
    rest.add_argument("vm_id")
    rest.add_argument("--snapshot", required=True)

    rec = sub.add_parser("recycle", help="Destroy idle VMs past TTL")
    rec.add_argument("--ttl-hours", type=int, default=24)
    rec.add_argument("--dry-run", action="store_true")

    lst = sub.add_parser("list", help="List VMs")
    lst.add_argument("--bot", default=None)

    args = p.parse_args()

    try:
        if args.cmd == "init-db":
            init_db()
            print(json.dumps({"status": "ok", "message": "sbos_vm_pool table ready"}, indent=2))
        elif args.cmd == "provision":
            print(json.dumps(provision(args.bot, args.profile, args.target_node, args.dry_run), indent=2))
        elif args.cmd == "attach":
            print(json.dumps(attach(args.bot), indent=2))
        elif args.cmd == "snapshot":
            print(json.dumps(snapshot(args.vm_id), indent=2))
        elif args.cmd == "restore":
            print(json.dumps(restore(args.vm_id, args.snapshot), indent=2))
        elif args.cmd == "recycle":
            print(json.dumps(recycle(args.ttl_hours, args.dry_run), indent=2))
        elif args.cmd == "list":
            rows = list_vms(args.bot)
            print(json.dumps([dict(r) for r in rows], indent=2, default=str))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
