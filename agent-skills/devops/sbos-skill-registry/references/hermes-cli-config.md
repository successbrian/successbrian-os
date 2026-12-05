# Hermes CLI Configuration for SBOS Skill Registry

**Goal:** Make `hermes skills search` / `install` / `update` query the internal
SBOS registry BEFORE falling back to the public Nous hub.

---

## 1. Add SBOS as a Skill Source

```yaml
# ~/.hermes/config.yaml  (or ~/.hermes/profiles/<profile>/config.yaml per-profile)
skills:
  sources:
    - name: "sbos-internal"
      url: "http://skill-registry.node-echo.tailnet:8080"
      priority: 10          # lower = checked first
    - name: "nous-hub"
      url: "https://hermes-agent.nousresearch.com"
      priority: 20
```

---

## 2. Usage

```bash
# Search across SBOS first, then Nous hub
hermes skills search "proxmox"

# Install from the internal registry explicitly
hermes skills install sbos-internal/sbos-vm-orchestrator

# Install by direct URL (works without a named source)
hermes skills install http://skill-registry.node-echo.tailnet:8080/api/skills/sbos-vm-orchestrator --name sbos-vm-orchestrator

# Update all skills from the internal source
hermes skills update --source sbos-internal

# List what's installed and from where
hermes skills list
```

---

## 3. Per-Profile Override

Each agent profile has its own config. To point a single profile at the registry:

```bash
hermes --profile oliabo-edina config edit
# add the same skills.sources block
```

Or via CLI:

```bash
hermes --profile oliabo-edina config set skills.sources '[{"name":"sbos-internal","url":"http://skill-registry.node-echo.tailnet:8080","priority":10}]'
```

---

## 4. Bot VM Bootstrap (Cloud-Init)

For freshly provisioned bot VMs, pull the required skills on first boot so the
agent can operate immediately:

```yaml
# cloud-init (added to sbos-vm-orchestrator VM templates)
runcmd:
  - SKILL_REGISTRY="http://skill-registry.node-echo.tailnet:8080"
  - |
    for skill in a2a-protocol hermes-agent ecosystem-utilities; do
      hermes skills install "$SKILL_REGISTRY/api/skills/$skill" --name "$skill" || true
    done
```

**Pin the skill list per bot profile** — a browser bot needs `computer-use`,
a scout needs `ai-prospecting`, etc. Don't blanket-install all 60+ skills;
each pulls only its own allowlist.

---

## 5. Caveats

- **`skills.sources` priority ordering** — Hermes dedupes by skill name; when the
  same skill exists in both sources, the lower-priority-number source wins. Keep
  `sbos-internal` at 10 so your curated versions shadow the public hub.
- **Direct URL install needs `--name`** when the URL doesn't embed the name in
  frontmatter — always pass `--name <skill>` for registry URLs.
- **Registry must be reachable over Tailscale** — if a bot VM's Tailscale isn't
  up yet, installs fail. Chain the install after `tailscale up` in cloud-init.
