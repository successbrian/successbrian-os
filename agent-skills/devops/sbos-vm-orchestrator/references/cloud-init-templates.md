# Cloud-Init Templates for SBOS VM Orchestrator

## Light Profile (CLI-only bots)

```yaml
#cloud-config
package_update: true
packages:
  - python3
  - python3-venv
  - git
  - curl
  - wget
  - unzip
  - htop
  - vim
write_files:
  - path: /opt/bot-bootstrap.sh
    permissions: "0755"
    content: |
      #!/bin/bash
      set -euo pipefail
      # Install Hermes terminal backend
      curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash -s -- --no-gateway
      # Register with A2A Hub
      cat > /etc/systemd/system/bot-a2a-register.service <<'EOF'
      [Unit]
      Description=Register bot with A2A Hub
      After=network-online.target
      Wants=network-online.target
      [Service]
      Type=oneshot
      ExecStart=/usr/local/bin/hermes a2a register --name ${BOT_NAME} --role ${BOT_ROLE}
      Environment=BOT_NAME=${BOT_NAME}
      Environment=BOT_ROLE=${BOT_ROLE}
      [Install]
      WantedBy=multi-user.target
      EOF
      systemctl enable bot-a2a-register
  - path: /etc/profile.d/bot-env.sh
    content: |
      export BOT_NAME="${BOT_NAME}"
      export BOT_ROLE="${BOT_ROLE}"
      export WORKSPACE="/workspace/${BOT_NAME}"
runcmd:
  - mkdir -p /workspace/${BOT_NAME}
  - chown -R bot:bot /workspace/${BOT_NAME}
  - bash /opt/bot-bootstrap.sh
  - systemctl start bot-a2a-register
users:
  - name: bot
    groups: [sudo, docker]
    shell: /bin/bash
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    lock_passwd: true
    ssh_authorized_keys:
      - ${SSH_PUBLIC_KEY}
```

---

## Browser Profile (Playwright + persistent Chrome)

```yaml
#cloud-config
package_update: true
packages:
  - python3
  - python3-venv
  - git
  - curl
  - wget
  - unzip
  - chromium-browser
  - xvfb
  - libnss3
  - libatk-bridge2.0-0
  - libdrm2
  - libxkbcommon0
  - libxcomposite1
  - libxdamage1
  - libxfixes3
  - libxrandr2
  - libgbm1
  - libasound2
write_files:
  - path: /opt/bot-bootstrap.sh
    permissions: "0755"
    content: |
      #!/bin/bash
      set -euo pipefail
      # Install Playwright + browsers
      python3 -m venv /opt/bot-venv
      /opt/bot-venv/bin/pip install --upgrade pip
      /opt/bot-venv/bin/pip install playwright
      /opt/bot-venv/bin/playwright install chromium
      /opt/bot-venv/bin/playwright install-deps chromium
      # Install Hermes terminal backend
      curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash -s -- --no-gateway
      # Persistent Chrome profile setup
      mkdir -p /home/bot/.config/chromium/Default
      cat > /home/bot/.config/chromium/Default/Preferences <<'CHROMEEOF'
      {
        "profile": {
          "password_manager_enabled": false,
          "credentials_enable_service": false
        },
        "browser": {
          "check_default_browser": false
        }
      }
      CHROMEEOF
      chown -R bot:bot /home/bot/.config/chromium
      # Register with A2A Hub
      cat > /etc/systemd/system/bot-a2a-register.service <<'EOF'
      [Unit]
      Description=Register bot with A2A Hub
      After=network-online.target
      Wants=network-online.target
      [Service]
      Type=oneshot
      ExecStart=/usr/local/bin/hermes a2a register --name ${BOT_NAME} --role ${BOT_ROLE}
      Environment=BOT_NAME=${BOT_NAME}
      Environment=BOT_ROLE=${BOT_ROLE}
      [Install]
      WantedBy=multi-user.target
      EOF
      systemctl enable bot-a2a-register
      # Snapshot Chrome profile daily
      cat > /etc/systemd/system/bot-chrome-snapshot.timer <<'TIMEREOF'
      [Unit]
      Description=Daily Chrome profile snapshot
      [Timer]
      OnCalendar=daily
      Persistent=true
      [Install]
      WantedBy=timers.target
      TIMEREOF
      cat > /etc/systemd/system/bot-chrome-snapshot.service <<'SERVICEEOF'
      [Unit]
      Description=Snapshot Chrome profile to /workspace
      [Service]
      Type=oneshot
      ExecStart=/bin/bash -c 'tar -czf /workspace/${BOT_NAME}/chrome-profile-$(date +%%F).tar.gz -C /home/bot/.config chromium'
      SERVICEEOF
      systemctl enable bot-chrome-snapshot.timer
  - path: /etc/profile.d/bot-env.sh
    content: |
      export BOT_NAME="${BOT_NAME}"
      export BOT_ROLE="${BOT_ROLE}"
      export WORKSPACE="/workspace/${BOT_NAME}"
      export PLAYWRIGHT_BROWSERS_PATH="/opt/bot-venv/lib/python3.*/site-packages/playwright/driver/package/.local-browsers"
      export CHROME_USER_DATA_DIR="/home/bot/.config/chromium"
runcmd:
  - mkdir -p /workspace/${BOT_NAME}
  - chown -R bot:bot /workspace/${BOT_NAME}
  - bash /opt/bot-bootstrap.sh
  - systemctl start bot-a2a-register
  - systemctl start bot-chrome-snapshot.timer
users:
  - name: bot
    groups: [sudo, docker]
    shell: /bin/bash
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    lock_passwd: true
    ssh_authorized_keys:
      - ${SSH_PUBLIC_KEY}
```

---

## Heavy Profile (GPU-accelerated)

```yaml
#cloud-config
package_update: true
packages:
  - python3
  - python3-venv
  - git
  - curl
  - wget
  - unzip
  - nvidia-driver-550
  - nvidia-container-toolkit
  - chromium-browser
  - xvfb
write_files:
  - path: /opt/bot-bootstrap.sh
    permissions: "0755"
    content: |
      #!/bin/bash
      set -euo pipefail
      # Install Playwright + browsers
      python3 -m venv /opt/bot-venv
      /opt/bot-venv/bin/pip install --upgrade pip
      /opt/bot-venv/bin/pip install playwright
      /opt/bot-venv/bin/playwright install chromium
      /opt/bot-venv/bin/playwright install-deps chromium
      # Install Hermes terminal backend
      curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash -s -- --no-gateway
      # GPU verification
      nvidia-smi || echo "GPU not detected - check passthrough"
      # Register with A2A Hub
      cat > /etc/systemd/system/bot-a2a-register.service <<'EOF'
      [Unit]
      Description=Register bot with A2A Hub
      After=network-online.target
      Wants=network-online.target
      [Service]
      Type=oneshot
      ExecStart=/usr/local/bin/hermes a2a register --name ${BOT_NAME} --role ${BOT_ROLE}
      Environment=BOT_NAME=${BOT_NAME}
      Environment=BOT_ROLE=${BOT_ROLE}
      [Install]
      WantedBy=multi-user.target
      EOF
      systemctl enable bot-a2a-register
  - path: /etc/profile.d/bot-env.sh
    content: |
      export BOT_NAME="${BOT_NAME}"
      export BOT_ROLE="${BOT_ROLE}"
      export WORKSPACE="/workspace/${BOT_NAME}"
      export CUDA_VISIBLE_DEVICES=0
      export PLAYWRIGHT_BROWSERS_PATH="/opt/bot-venv/lib/python3.*/site-packages/playwright/driver/package/.local-browsers"
runcmd:
  - mkdir -p /workspace/${BOT_NAME}
  - chown -R bot:bot /workspace/${BOT_NAME}
  - bash /opt/bot-bootstrap.sh
  - systemctl start bot-a2a-register
users:
  - name: bot
    groups: [sudo, docker, video, render]
    shell: /bin/bash
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    lock_passwd: true
    ssh_authorized_keys:
      - ${SSH_PUBLIC_KEY}
```

---

## Variable Substitution (done by orchestrator)

| Variable | Source |
|----------|--------|
| `${BOT_NAME}` | `bot_name` parameter |
| `${BOT_ROLE}` | Derived from bot_name or passed explicitly |
| `${SSH_PUBLIC_KEY}` | Vault: `secret/ssh/bot_vm_key.pub` |
| `${WORKSPACE}` | `/workspace/${BOT_NAME}` |

---

## Proxmox Cloud-Init Drive (ide2)

The orchestrator renders the appropriate template above, writes it to a temporary file, and passes it as the `ide2` cloud-init drive:

```bash
# Proxmox expects cloud-init at ide2=local:cloudinit
# We write the rendered YAML to /var/lib/vz/snippets/bot-{name}.yaml
# Then reference it: ide2=local:snippets/bot-{name}.yaml
```