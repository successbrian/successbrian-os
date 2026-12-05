# Tailscale Setup for SBOS Skill Registry

**Goal:** Make the registry reachable from any bot VM on any node via a stable
hostname, NOT a raw IP that changes.

---

## 1. Install Tailscale (inside LXC)

```bash
# Ubuntu 24.04 LXC
curl -fsSL https://tailscale.com/install.sh | sh
```

---

## 2. Authenticate with Auth Key (from Vault)

```bash
# Read the auth key from Vault — do NOT hardcode it
export TS_AUTHKEY=$(vault kv get -field=authkey sbos/tailscale/skill-registry)

# Bring up Tailscale with a stable hostname
sudo tailscale up \
  --authkey="$TS_AUTHKEY" \
  --hostname=skill-registry \
  --advertise-routes=100.118.196.0/24 \
  --accept-dns=false
```

**Why `--advertise-routes=100.118.196.0/24`:** advertises the SBOS mesh subnet
so bot VMs on the DL380s / K11s can route to the registry through the Tailscale
mesh without every node needing a direct route.

---

## 3. Verify

```bash
tailscale status
# Expect: 100.x.y.z   skill-registry   altair@   linux   active; direct
tailscale ip -4
```

---

## 4. Enable MagicDNS Hostname

In the Tailscale admin console, ensure **MagicDNS** is enabled for the tailnet.
Then the registry is reachable as:

```
http://skill-registry.node-echo.tailnet:8080
```

(`node-echo` = the Tailscale device name of the Proxmox host, or use the
flat `skill-registry.<tailnet>.ts.net` name if MagicDNS is configured that way.
Pick one and pin it in the skill so all consumers match.)

---

## 5. Firewall (ufw inside LXC)

```bash
sudo ufw allow in on tailscale0 to any port 8080 proto tcp
sudo ufw enable
```

**Only the Tailscale interface.** Do NOT expose 8080 on the WAN-facing
interface — the registry is internal-only.

---

## 6. Pin the Hostname in the Skill

Once MagicDNS resolves, update this skill's `SKILL.md` so every consumer
(cloud-init, sync script, Hermes config) uses the SAME hostname. Mismatched
hostnames are the #1 cause of "registry unreachable" reports on fresh VMs.

---

## Verification Checklist

```bash
# From the LXC itself
curl -s http://localhost:8080/health

# From another node on the tailnet (e.g. K11-Alpha)
curl -s http://skill-registry.node-echo.tailnet:8080/health

# From a fresh bot VM (should work once Tailscale is up)
curl -s http://skill-registry.node-echo.tailnet:8080/api/categories
```

Success: all three return 200. If #2 or #3 fail, check `tailscale status` and
MagicDNS, not the FastAPI app.
