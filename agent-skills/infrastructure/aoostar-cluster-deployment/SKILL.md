---
name: aoostar-cluster-deployment
description: Deploy Aoostar cluster for penny-8k workers.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Aoostar Cluster Deployment Skill

**Trigger:** User wants to deploy or expand a cluster of Aoostar24-680m-a/b nodes for LLM inference workloads (penny‑8k workers) using a shared PostgreSQL task queue.

**Purpose:** Provides a repeatable, verified workflow for procuring, configuring, validating, and operating a homogeneous 2‑node‑per‑worker Aoostar MACO cluster, including networking, BIOS, OS, software stack, systemd services, monitoring, and cluster‑wide validation.

## Steps

1. **Procure hardware**  
   - Order Aoostar24-680m‑a/b units (identical spec: Ryzen 7 6850H, 24 GB LPDDR5X‑6400, 1 TB NVMe, Radeon 680M iGPU with 16 GB UMA, dual 2.5GbE, dual USB4 40Gbps, OCuLink, 120 W DC brick).  
   - Optionally purchase a 2.5GbE switch (≥5 ports) if not already available.

2. **BIOS configuration (per node)**  
   - Set UMA=16 GB.  
   - Lock TDP to Performance (65‑70 W).  
   - Apply PBO Curve Optimizer –15 all‑core.  
   - Disable unused I/O (serial, parallel, etc.).  
   - Save and exit.

3. **OS installation**  
   - Install Ubuntu 24.04 LTS Server (minimal, no GUI, no snap, no unattended‑upgrades).  
   - Create user `successbrian` with sudo access.  
   - Install SSH server (`openssh-server`).  

4. **Bloat elimination**  
   - Remove GUI packages (`ubuntu-desktop*`, `gnome*`).  
   - Disable snapd: `systemctl disable --now snapd`.  
   - Disable unattended‑upgrades.  
   - Tune `journald` (Storage=volatile, RateLimitInterval=30s, RateLimitBurst=1000).  
   - Create 2 GB swapfile (`fallocate -l 2G /swapfile`, chmod 600, mkswap, swapon, add to /etc/fstab).  
   - Disable core dumps (`* hard core 0` in /etc/security/limits.conf).  
   - Disable auditd (`systemctl disable --now auditd`).  
   - Periodically clean APT cache (`apt-get clean`).

5. **Install ROCm & dependencies**  
   ```bash
   sudo apt-get update
   sudo apt-get install -y rocm-hip-sdk linux-firmware
   ```

6. **Build llama.cpp (HIP backend)**  
   - Use the verified `build_llama.sh` script (see references).  
   - Ensure it sets `-DGGML_HIPBLAS=ON -DAMDGPU_TARGETS=gfx1031 -DCMAKE_BUILD_TYPE=Release`.  
   - Build with `cmake --build . --config Release -j $(nproc)`.  
   - Output binaries to `~/llama.cpp/build/bin/` (includes `llama-server`).

7. **Prepare model directory**  
   ```bash
   sudo mkdir -p /opt/penny/models
   sudo chown successbrian:successbrian /opt/penny/models
   ```
   - Download `Qwen2.5-7B-Instruct-Q6_K.gguf` (~6.5 GB) from HuggingFace (`bartowski/Qwen2.5-7B-Instruct-GGUF`) to `/opt/penny/models/`.

8. **Create systemd service templates**  
   - Copy unit files from `AOOSTAR24-680M-A_DEPLOYMENT.md` (adjust ports and description).  
   - Example for worker‑1 on node a:  
     ```
     [Unit]
     Description=penny-8k worker-1 on aoostar24-680m-a
     After=network-online.target
     Wants=network-online.target

     [Service]
     Type=simple
     User=successbrian
     WorkingDirectory=/home/successbrian/llama.cpp/build/bin
     ExecStart=/home/successbrian/llama.cpp/build/bin/llama-server --model /opt/penny/models/Qwen2.5-7B-Instruct-Q6_K.gguf --n-gpu-layers 999 --ctx 8192 --batch 512 --parallel 2 --cont-batching --cache-type-k q4_0 --cache-type-v q4_0 --temp 0.1 --host 0.0.0.0 --load-mode mmap --port 11434
     Restart=on-failure
     RestartSec=10
     LimitNOFILE=65536

     [Install]
     WantedBy=multi-user.target
     ```
   - Create similar files for worker‑2 (port 11435) and adjust for other nodes (b: 11436/11437, c: 11438/11439, d: 11440/11441).

9. **Enable and start services**  
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now penny-8k-worker-1.service penny-8k-worker-2.service
   ```

10. **Smoke test (per worker)**  
    ```bash
    curl -s -X POST http://localhost:<port>/completion \
      -H "Content-Type: application/json" \
      -d '{"prompt":"Extract email and scam flag: \\"Contact me at test@example.com\\"","temperature":0.1,"max_tokens":64}' | jq .
    ```
    Expect a valid JSON response.

11. **Load test (optional, per node)**  
    - Run a loop of ~100 tasks to verify basic throughput (~60 tasks/hr/worker target).

12. **Monitoring & validation commands (quick reference)**  
    - VRAM usage: `rocm-smi --showuse`  
    - GPU temp: `rocm-smi --showtemp`  
    - CPU boost: `cpupower frequency-info`  
    - Tailscale connection: `tailscale status`  
    - Disk usage: `df -h /opt/penny`  
    - Pending queue length: `psql -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM penny_task_queue WHERE status='pending';"`  
    - MCE/hardware errors: `dmesg -T | grep -iE "mce|machine check|hardware error|threshold"`  
    - Worker logs: `journalctl -f -u penny-8k-worker-1 | grep -iE "error|panic|segfault|killed"`

13. **30‑minute burn‑in (Curve‑Optimizer stability validation)**  
    - Verify PBO applied via `cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` under load.  
    - Run the 30‑min burn‑in loop (provided in deployment doc).  
    - Watch for MCE/hardware errors; if errors appear, reset PBO to "Auto" in BIOS and re‑test.

14. **Clustering & load distribution**  
    - All workers (2 per node × N nodes) connect to the same PostgreSQL database (`ecosystem_central`) and consume tasks from `penny_task_queue`.  
    - Queue table columns: `id`, `payload` (JSON), `status` ('pending','processing','done','failed'), `worker_id`, `started_at`, `finished_at`.  
    - Workers claim a task via:  
      ```sql
      UPDATE penny_task_queue
         SET status='processing', worker_id=<hostname>
       WHERE id=(SELECT id FROM penny_task_queue WHERE status='pending' LIMIT 1 FOR UPDATE SKIP LOCKED)
       RETURNING *;
      ```  
    - This provides natural work‑stealing and load balancing without a central dispatcher.  
    - Optionally deploy a simple reverse proxy (e.g., nginx) on a VIP for health‑checking, but not required for task distribution.

15. **Monitoring & alerting (cluster‑wide)**  
    - Leverage existing SBOS monitoring pipelines: each node reports VRAM, GPU temp, CPU load, disk, tailscale status via cron jobs to Redis or directly to Postgres.  
    - Create a dashboard (Grafana or custom) showing per‑node and aggregate metrics:  
      • Average VRAM usage per worker  
      • Pending queue depth  
      • Tasks completed per hour (cluster‑wide)  
      • Error rates (MCE, segfaults, timeouts)  
    - Set alerts:  
      • VRAM > 14 GB per worker  
      • GPU temp > 85 °C  
      • Pending queue > 5000 (backpressure)  
      • Any node offline (tailscale missing)

16. **Networking & switch recommendation**  
    - Each node provides two 2.5GbE Ethernet ports (Intel I226‑V) and two USB4 40Gbps ports.  
    - For the penny‑8k worker queue (small JSON task payloads), the 2.5GbE links are more than sufficient.  
    - **Recommended switch:** unmanaged 2.5GbE switch with ≥5 ports (e.g., Netgear GS110EMX, TP‑Link TL‑SX105). Connect one port from each node; fifth port can uplink to existing LAN or be left free.  
    - **Optional 10GbE path:** if higher bandwidth is ever needed (shared NVMe over Fabric, large log aggregation, frequent model swaps), use USB4 ports with a USB4→10GbE adapter (ASIX AX88179 or Realtek RTL8156 based) and connect to a 10GbE switch. The USB4 controller supports 40 Gbps, so a 10GbE adapter will not be bottlenecked.  
    - **Cabling:** Cat5e or better (Cat6 recommended) for 2.5GbE; for USB4→10GbE use the adapter’s supplied cable or a high‑quality USB‑C to USB‑C cable supporting 20 Gbps+.  
    - **Configuration:** No special VLAN or trunking needed; all nodes can reside in the same subnet. Ensure tailscale is installed and active on each node; it encrypts traffic over the physical links. Test connectivity: `ping` between tailscale IPs and verify PostgreSQL access from each node.

17. **Validation & acceptance criteria**  
    - **Per‑node baseline (before adding to cluster):**  
      • Smoke test passes on both workers.  
      • Load test shows ≥ 60 tasks/hr per worker (≈120 tasks/hr per node) with no errors.  
      • 30‑min burn‑in clean (no MCE, no segfaults).  
      • VRAM stable < 15.5 GB under load.  
      • GPU temp < 85 °C.  
    - **Cluster validation (after all nodes online):**  
      • Observe pending queue drain rate; target ≥ 480 tasks/hr cluster‑wide (8 workers × 60 tasks/hr for a 4‑node cluster).  
      • Verify work distribution: each node processes roughly equal share (±20%).  
      • No increase in error rates compared to single‑node baseline.  
    - **Long‑term soak:**  
      • Run cluster for 24 hours under normal workload (penny‑8k tasks from MSV scraper, lead enrichment, etc.).  
      • Log any restarts, errors, or performance degradation.

18. **Records to update**  
    - `/home/successbrian/memory/YYYY-MM-DD.md` – daily log (summary of decisions, hardware order, deployment progress, validation results).  
    - `/home/successbrian/outbox.md` – fleet broadcast (short note once cluster is live).  
    - `public.knowledge_bridge` (table) – insert row with `target='all'`, `source='altair'`, message summarising key take‑aways (cluster design, worker‑queue pattern, monitoring).  
    - `public.agent_dreams` (table) – insert row (`agent='altair'`, `category='infrastructure'`, `title='Aoostar24-680m 4‑node MACO cluster'`, content with insights).  
    - `/home/agents/workspace/approved_tweaks.md` (optional) – each line: `<date> | <variable> | <value> | <result> | <deploy to all? (Y/N)>`.

19. **Next steps**  
    1. Order additional Aoostar24-680m‑a/b nodes (same spec as existing).  
    2. Prepare bootable Ubuntu 24.04 image (cloud‑image or netboot).  
    3. Apply BIOS configuration on all nodes.  
    4. Deploy OS (parallel imaging or manual install).  
    5. Run bloat‑elimination script (centralized or per‑node).  
    6. Install ROCm & dependencies on all nodes.  
    7. Build llama.cpp on one node, copy binary to others (or build on each).  
    8. Distribute model via rsync or shared NFS (each node gets its own copy).  
    9. Create and enable systemd services with unique ports per worker.  
    10. Start workers and verify they can claim tasks from `penny_task_queue`.  
    11. Run smoke and load tests on each node.  
    12. Perform 30‑min burn‑in on each node (can stagger).  
    13. Validate cluster‑wide throughput and adjust worker count if needed (e.g., increase `--parallel` or `--batch` if VRAM headroom allows).  
    14. Document results and update AnythingLLM/PostgreSQL knowledge bases.

20. **Cost estimation (approx.)**  
    - Aoostar24-680m‑a/b: ~\$550–\$650 per unit.  
    - Four nodes: ~\$2,200–\$2,600 total.  
    - Additional costs: power bricks, tailscale licenses (free tier), optional NVMe spare.

21. **Risks & mitigations**  
    - **Model download failure:** keep a local mirror of the GGUF file on the NAS; verify checksum.  
    - **BIOS settings reset:** document BIOS config; create a checklist and verify after each power cycle.  
    - **Worker crash loops:** enable `Restart=on-failure` in systemd; monitor logs; if persistent, investigate llama.cpp version or flags.  
    - **Queue backlog:** monitor pending queue; if sustained > 5000, consider adding more workers or optimizing task payload size.  
    - **Thermal throttling:** ensure adequate airflow; verify PBO –15 keeps temps in check; consider undervolting further if needed.  
    - **Network partition:** tailscale provides mesh connectivity; if a node loses tailscale, it can still work locally but won’t receive new tasks until reconnected (workers finish current task and then wait).

**End of skill.**