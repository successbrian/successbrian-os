# Systemd Units for SBOS Skill Registry

## Service Unit

```ini
# /etc/systemd/system/skill-registry.service
[Unit]
Description=SBOS Private Skill Registry (FastAPI)
After=network-online.target tailscale.service
Wants=network-online.target tailscale.service

[Service]
Type=simple
User=skill-registry
Group=skill-registry
WorkingDirectory=/opt/skill-registry
Environment=PATH=/opt/skill-registry/venv/bin:/usr/local/bin:/usr/bin:/bin
Environment=PYTHONPATH=/opt/skill-registry
ExecStart=/opt/skill-registry/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8080 --workers 1
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal
SyslogIdentifier=skill-registry

# Security hardening
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ReadWritePaths=/var/lib/skill-registry
ProtectHome=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes

[Install]
WantedBy=multi-user.target
```

## Timer Unit (Daily Sync)

```ini
# /etc/systemd/system/skill-registry-sync.timer
[Unit]
Description=Daily sync of SBOS Skill Registry with internal skills

[Timer]
OnCalendar=daily
Persistent=true
RandomizedDelaySec=1h

[Install]
WantedBy=timers.target
```

## Sync Service Unit

```ini
# /etc/systemd/system/skill-registry-sync.service
[Unit]
Description=Sync SBOS Skill Registry with internal skill catalog
After=network-online.target skill-registry.service
Wants=network-online.target skill-registry.service

[Service]
Type=oneshot
User=skill-registry
Group=skill-registry
WorkingDirectory=/opt/skill-registry
Environment=PATH=/opt/skill-registry/venv/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=/opt/skill-registry/venv/bin/python /opt/skill-registry/sync.py
StandardOutput=journal
StandardError=journal
SyslogIdentifier=skill-registry-sync

[Install]
WantedBy=multi-user.target
```

## Sync Script

```python
# /opt/skill-registry/sync.py
#!/usr/bin/env python3
"""
Daily sync script for SBOS Skill Registry.
- Pushes internal skills from ~/.hermes/profiles/altair/skills/
- Optionally pulls approved public skills from Nous hub
"""
import os
import json
import requests
from pathlib import Path

REGISTRY_URL = "http://localhost:8080"
SKILLS_ROOT = Path("/home/successbrian/.hermes/profiles/altair/skills")
ALLOWED_PUBLIC_SKILLS = [
    # Add Nous hub skills you want mirrored
]

def push_skill(skill_dir: Path):
    """Push a single skill to the registry."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return
    
    # Parse frontmatter
    import yaml
    content = skill_md.read_text()
    if not content.startswith("---"):
        return
    
    parts = content.split("---", 2)
    if len(parts) < 3:
        return
    
    frontmatter = yaml.safe_load(parts[1])
    skill_name = frontmatter.get("name", skill_dir.name)
    
    # Build payload
    payload = {
        "name": skill_name,
        "version": frontmatter.get("version", "1.0.0"),
        "description": frontmatter.get("description", ""),
        "category": frontmatter.get("category", "devops"),
        "tags": frontmatter.get("tags", []),
        "author": frontmatter.get("author", "Altair"),
        "license": frontmatter.get("license", "MIT"),
        "homepage": frontmatter.get("homepage", ""),
        "related_skills": frontmatter.get("related_skills", []),
        "skill_md": content,
        "published_by": "sync-script"
    }
    
    # Check if exists
    resp = requests.get(f"{REGISTRY_URL}/api/skills/{skill_name}")
    if resp.status_code == 200:
        # Update
        requests.patch(f"{REGISTRY_URL}/api/skills/{skill_name}", json=payload)
        print(f"Updated: {skill_name}")
    else:
        # Create
        requests.post(f"{REGISTRY_URL}/api/skills", json=payload)
        print(f"Created: {skill_name}")
    
    # Push reference files
    refs_dir = skill_dir / "references"
    if refs_dir.exists():
        for ref_file in refs_dir.rglob("*"):
            if ref_file.is_file():
                rel_path = ref_file.relative_to(skill_dir)
                with open(ref_file, "rb") as f:
                    requests.post(
                        f"{REGISTRY_URL}/api/skills/{skill_name}/files/{rel_path}",
                        files={"file": (str(rel_path), f, "text/markdown")}
                    )

def main():
    print("Starting SBOS Skill Registry sync...")
    
    # Push all internal skills
    for category_dir in SKILLS_ROOT.iterdir():
        if category_dir.is_dir() and not category_dir.name.startswith("."):
            for skill_dir in category_dir.iterdir():
                if skill_dir.is_dir() and not skill_dir.name.startswith("."):
                    try:
                        push_skill(skill_dir)
                    except Exception as e:
                        print(f"Error syncing {skill_dir}: {e}")
    
    print("Sync complete.")

if __name__ == "__main__":
    main()
```

## Enable and Start

```bash
# Create user
useradd -r -s /bin/bash -d /opt/skill-registry skill-registry
mkdir -p /opt/skill-registry /var/lib/skill-registry
chown -R skill-registry:skill-registry /opt/skill-registry /var/lib/skill-registry

# Deploy app
cp -r /path/to/app /opt/skill-registry/app
cp /path/to/sync.py /opt/skill-registry/sync.py
chown -R skill-registry:skill-registry /opt/skill-registry

# Install units
cp skill-registry.service /etc/systemd/system/
cp skill-registry-sync.service /etc/systemd/system/
cp skill-registry-sync.timer /etc/systemd/system/

systemctl daemon-reload
systemctl enable --now skill-registry
systemctl enable --now skill-registry-sync.timer

# Verify
systemctl status skill-registry
curl http://localhost:8080/health
```