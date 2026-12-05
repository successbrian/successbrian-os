# Foxtrot5 Local Access Pattern - USB Bootstrap Setup

## When foxtrot5 is a fresh Ubuntu install (not yet online)

Brian may be reinstalling Ubuntu on a USB drive that will boot as foxtrot5. Setup files are staged on Alpha's USB drive for post-install bootstrap.

### Setup files location on Alpha
```
/mnt/foxtrot5-persist/foxtrot5-setup/  (casper-rw partition, mounted from /dev/sda2)
```

### Files prepared on USB (covers both Qwen 2.5 7B and Gemma 4 E4B variants)
- `setup-all.sh` - Combined bootstrap (WiFi + Tailscale + Scraping + LLM)
- `setup_foxtrot5.sh` - Basic scraping setup only
- `setup-qwen2.5-7b.sh` - Qwen 2.5 7B LLM setup (text inference, 16GB compatible)
- `setup-gemma4-e4b.sh` - Gemma 4 E4B LLM setup (multimodal inference, ~4GB)
- `setup-holehe.sh` - Email social checker (holehe) setup
- `setup-maigret.sh` - Social profile finder (maigret) setup
- `setup-searxng.sh` - LinkedIn profile search setup via SearXNG
- `linkedin_finder.py` - SearXNG-based LinkedIn profile finder
- `setup-bridge-nat.sh` - WiFi-to-Ethernet bridge/NAT for foxtrot4
- `setup-worker-extras.sh` - ffmpeg, opencv, health API, logrotate
- `mantis-msv@.service` - Systemd template for scrapers
- `pull-workload.py` - Pull from people.tasks (MSV) + oliabo_leads (Holehe) + people.people (Maigret)
- `sync-results.py` - Push results to Alpha + complete tasks
- `msv_scraper_mantis.py` - Playwright scraper for offline SQLite processing
- `schema.sql` - SQLite schema (workload_msv has task_id column for queue tracking)
- `database.env.template` - DB config template

### Model Choice (16GB DDR4)
- **Qwen 2.5 7B Q6_K**: ~4.2GB, good coding ability, text-only
- **Gemma 4 E4B Q6_K**: ~4GB, multimodal (image/audio/text), fits 16GB

### mantis_user Database Setup (run on Alpha)
```sql
CREATE ROLE mantis_user WITH LOGIN PASSWORD 'mantis_scrape_2026';
GRANT CONNECT ON DATABASE people_unified TO mantis_user;
GRANT USAGE ON SCHEMA people TO mantis_user;
GRANT USAGE ON SCHEMA lead_scraper TO mantis_user;
GRANT SELECT ON people.tasks TO mantis_user;
GRANT SELECT, UPDATE ON people.people TO mantis_user;
GRANT SELECT, UPDATE ON lead_scraper.oliabo_leads TO mantis_user;
GRANT SELECT ON people.phones TO mantis_user;
GRANT INSERT ON people.emails TO mantis_user;
GRANT INSERT ON people.phones TO mantis_user;
GRANT INSERT ON people.personal_connections TO mantis_user;
```

Also add to pg_hba.conf for Tailscale access:
```
host people_unified mantis_user 100.0.0.0/8 scram-sha-256
```

### Post-install bootstrap
```bash
# Combined setup (WiFi, Tailscale, scraping, Qwen 2.5 7B LLM):
sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-all.sh

# Then extras (multimodal libs, health API):
sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-worker-extras.sh

# Verify setup:
sudo bash /mnt/foxtrot5-persist/foxtrot5-setup/verify-setup.sh
```

### WiFi-to-Ethernet bridge flow
1. foxtrot5 connects to WiFi via USB-A adapter
2. Edit `/etc/wpa_supplicant/wpa_supplicant.conf` for network
3. Run `setup-bridge-nat.sh` to create bridge `br0` and NAT rules
4. foxtrot4 connects via ethernet with static IP in same subnet
5. Both can reach Alpha's Tailscale IP (100.118.53.47) for DB access

### After WiFi connects
```bash
sudo tailscale up
# Copy database.env with password set
scp successbrian@100.118.53.47:/home/successbrian/.hermes/profiles/altair/secrets/foxtrot5-database.env /opt/mantis/config/database.env
sudo chmod 600 /opt/mantis/config/database.env
sudo systemctl start mantis-msv@{1..4}
```

### Model Inference Setup
On foxtrot5 (16GB DDR4), either:
- **Qwen 2.5 7B** for text coding tasks (~4.2GB Q6_K)
- **Gemma 4 E4B** for multimodal enrichment (~4GB Q6_K, image/audio/text)

### The MSV Tasks Queue
The "special table" is `people.tasks` with `task_type='msv_enrich'` and `status='pending'`. This is the authoritative MSV queue, not a separate `msv_queue` table. See `references/foxtrot5-local-sqlite-workflow.md`.