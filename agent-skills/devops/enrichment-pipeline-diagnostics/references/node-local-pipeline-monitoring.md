# Node-local pipeline monitoring and SBOS reporting

Use this pattern when a source pipeline lives on a remote node but reports into a central SBOS database.

## Host semantics

- `localhost` means the machine where the Python process is executing. It does not follow SSH, SCP, or the node name used by an operator.
- If the source database is only present on Node Zero, deploy and run the monitor on Node Zero. Running the same script on Alpha makes `localhost` mean Alpha.
- Confirm execution context before debugging SQL: `hostname`, `ip addr`, and live schema inspection from the same user/service context that will run the monitor.

## Deployment checklist

1. Inspect the live source schema on the source node with `\d schema.table`; do not infer table names from another database.
2. Copy the monitor and systemd unit to the source node.
3. Set service ownership explicitly. A PostgreSQL role such as `memory_writer` is not automatically a Linux account.
4. Prefer a dedicated OS account plus a least-privilege database role. If an existing service must run as root, use a root-owned `.pgpass` with mode `0600`; never place a password in the unit file, command line, logs, or environment exposed through `systemctl show`.
5. Connect to the central SBOS database over its actual network address. Keep source-local PostgreSQL on a Unix socket or `localhost`.
6. Run `systemctl daemon-reload`, enable the unit, and execute one foreground `--once` test before relying on the timer/service.
7. Verify all three layers independently:
   - source query succeeds on the source node;
   - systemd unit is active and its journal contains no traceback;
   - snapshot/outbox/task rows appear in central SBOS with expected idempotency keys.

## Query safety

- Use bounded time windows, statement timeouts, and tables with suitable indexes.
- Count actual pipeline writes and identity-link gaps, not only task completions.
- Avoid full scans of very large `people.people`; pre-aggregate from the smaller pipeline tables and join only bounded samples or indexed keys.
- Test every SQL statement against the source node's PostgreSQL version and schema before deployment.

## Verification example

```bash
ssh root@NODE_ZERO 'hostname && python3 /root/.hermes/scripts/pipeline-monitor.py --once'
ssh root@NODE_ZERO 'systemctl restart pipeline-monitor.service && journalctl -u pipeline-monitor.service -n 30 --no-pager'
psql -h CENTRAL_SBOS_IP -U memory_writer -d ecosystem_central \
  -c "SELECT created_at, payload FROM successbrian_os.outbox ORDER BY created_at DESC LIMIT 3;"
```

Redact credentials in saved references and user-facing output.