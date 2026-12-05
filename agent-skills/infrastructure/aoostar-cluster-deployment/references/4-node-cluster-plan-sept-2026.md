# Aoostar 4-Node MACO Cluster Plan (September 2026)

This document captures the specific details from the September 3, 2026 conversation about planning a 4-node Aoostar24-680m cluster.

## Key Discussion Points

1. **Existing Infrastructure**: We already have two Aoostar24-680m-a/b nodes deployed (from August 2026)
2. **Goal**: Order two more identical nodes to create a 4-node cluster
3. **Networking Requirements**: 
   - Each node has dual 2.5GbE Ethernet ports (Intel I226-V)
   - Each node has dual USB4 40Gbps ports
   - For the penny-8k worker queue (small JSON task payloads), 2.5GbE is sufficient
   - Optional 10GbE path via USB4->10GbE adapters if higher bandwidth needed

## Switch Recommendation
- Unmanaged 2.5GbE switch with ≥5 ports (e.g., Netgear GS110EMX, TP-Link TL-SX105)
- Connect one port from each node to the switch
- Fifth port can uplink to existing LAN or be left free
- For managed features (VLANs, LACP, monitoring): smart-managed 2.5GbE switch (e.g., Netgear GS110TPP, Zyxel XGS1210-12)

## Optional 10GbE Path
- Use USB4 ports with USB4->10GbE adapter (ASIX AX88179 or Realtek RTL8156 based)
- Connect to 10GbE switch
- USB4 controller supports 40Gbps, so 10GbE adapter won't be bottlenecked

## Cabling
- Cat5e or better (Cat6 recommended) for 2.5GbE
- For USB4->10GbE: adapter's supplied cable or high-quality USB-C to USB-C supporting 20Gbps+

## Configuration
- No special VLAN/trunking needed for basic setup
- All nodes in same subnet
- Ensure tailscale installed and active on each node (encrypts traffic)
- Test connectivity: ping between tailscale IPs, verify PostgreSQL access

## Validation Criteria
- Per-node: ≥60 tasks/hr/worker, clean 30-min burn-in, VRAM <15.5GB, GPU temp <85°C
- Cluster-wide: ≥480 tasks/hr for 4-node cluster (8 workers × 60 tasks/hr)
- Work distribution: each node processes roughly equal share (±20%)
- 24-hour soak test under normal workload

## Cost Estimate
- Aoostar24-680m-a/b: ~$550-$650 per unit
- Four nodes: ~$2,200-$2,600 total
- Additional: power bricks, tailscale licenses (free tier), optional NVMe spare

## Next Steps from Conversation
1. Order two additional Aoostar24-680m-a/b nodes (same spec as existing two)
2. Prepare bootable Ubuntu 24.04 image
3. Apply BIOS configuration (UMA=16GB, TDP=Performance, PBO -15 all-core) on all four nodes
4. Deploy OS to all four nodes
5. Run bloat-elimination script
6. Install ROCm & dependencies
7. Build llama.cpp (HIP backend, gfx1031 target)
8. Distribute model via rsync/shared NFS
9. Create and enable systemd services with unique ports per worker
10. Start workers and verify they can claim tasks from penny_task_queue
11. Run smoke and load tests on each node
12. Perform 30-min burn-in on each node (can stagger)
13. Validate cluster-wide throughput and adjust if needed
14. Document results and update knowledge bases

## Related Files
- `/home/successbrian/workspace/AOOSTAR_DEPLOYMENT_AND_EXPERIMENTATION_PLAN.md` (original 2-node plan)
- `/home/agents/workspace/AOOSTAR24-680M-A_DEPLOYMENT.md`
- `/home/agents/workspace/AOOSTAR24-680M-B_DEPLOYMENT.md`
- `/home/agents/workspace/build_llama.sh`
- `/home/successbrian/memory/2026-08-26.md`