# Verification Patterns — SBOS Deployment (21/21 PASSED)

**Purpose:** Fresh ad-hoc verification checklist to run after any service change. Run before declaring deployment stable.

**When to run:** After any `systemctl restart`, service config change, or sbos_db.py modification. Never declare deployment stable without running this.

**Run method:**
```bash
python3 /tmp/hermes-verify-changed.py  # or inline checks against current state
```