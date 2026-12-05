# Node-Zero SSH Access

**Host:** srv1485029 (tailscale IP: 100.118.196.66)
**Key:** `~/.ssh/altair_nodezero` (generated for altair@node-zero)
**User:** root
**Tailscale hostname:** `srv1485029.tail957751.ts.net`

## Connect
```bash
ssh -i ~/.ssh/altair_nodezero -o StrictHostKeyChecking=accept-new root@srv1485029.tail957751.ts.net
```

## Pitfalls
- `successbrian` user: permission denied (publickey) — use `root`
- `altair` user: permission denied — use `root`
- `tailscale ssh`: host key verification fails (strict mode) — use raw ssh with -i flag
- `tailscale ssh --hostname`: flag `--hostname` does not exist on this version
