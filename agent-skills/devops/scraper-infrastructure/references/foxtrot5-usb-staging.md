# Foxtrot5 USB Staging

When foxtrot5 needs reinstallation or setup via USB, the files are staged on Alpha at `/mnt/foxtrot5-persist/foxtrot5-setup/`.

## USB Layout

The USB has two partitions:
- **sda1** (ISO partition, read-only): Ubuntu installer, not writable
- **sda2** (casper-rw, persistent): Contains setup files, ~2GB available

## Files Available

```
/mnt/foxtrot5-persist/foxtrot5-setup/
├── setup-all.sh             # Combined WiFi + Tailscale + Scraping + Gemma 4 E4B
├── setup-gemma4-e4b.sh      # LLM setup only
├── setup-worker-extras.sh     # ffmpeg, opencv, health API, logrotate
├── setup-bridge-nat.sh      # WiFi-to-Ethernet bridge
├── setup-maigret.sh         # Social profile finder
├── setup-holehe.sh          # Email social checker
├── setup-searxng.sh         # LinkedIn profile search
├── linkedin_finder.py       # SearXNG LinkedIn search script
├── mantis-msv@.service      # Systemd scraper template
├── msv_scraper_mantis.py    # Remote DB wrapper
├── msv_scraper.py           # Placeholder (real one fetched from Alpha)
├── database.env.template      # DB config template
├── fetch-scrapers.sh        # SCP script to get real scraper
└── README.md                # Setup instructions
```

## Post-Install Flow

1. **Boot from USB installer**
2. **After first boot**, mount the persistent partition:
   ```bash
   # Mount casper-rw partition
   sudo mkdir -p /mnt/foxtrot5-persist
   sudo mount /dev/sda2 /mnt/foxtrot5-persist
   ```
3. **Run combined setup**:
   ```bash
   sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-all.sh
   sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-worker-extras.sh
   ```
4. **Configure** (WiFi, DB password, Tailscale)
5. **Download Gemma 4 E4B** (see gemma4-e4b-setup.md)

## Database User

The `mantis_user` PostgreSQL role exists on Alpha with appropriate permissions. Password is generated programmatically during setup.

## Bridge Mode

After WiFi connects, run bridge script to share internet via ethernet:
```bash
sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-bridge-nat.sh
```

This allows foxtrot4 to connect through foxtrot5's ethernet port.