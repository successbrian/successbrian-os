# Service Kill + Zombie Detection (Aug 2026)

## Zombie service — deleted WorkingDirectory (CHDIR crash loop)

`status=200/CHDIR` + "Changing to the requested working directory failed: No such file or
directory" in `journalctl -u <unit>` = the unit's `WorkingDirectory=` (or `ExecStart=` path)
was deleted/moved. The service crash-loops forever (observed 1,257 restarts on `vera-worker`).
The fix is REMOVAL, not diagnosis:

```bash
systemctl cat <unit> | grep -E "WorkingDirectory|ExecStart"   # confirm the path is gone
sudo systemctl stop <unit>; sudo systemctl disable <unit>
sudo rm -f /etc/systemd/system/<unit>.service; sudo systemctl daemon-reload
# also remove the orphaned code dir (e.g. /home/alpha_agents/<name>/) + any stale unit copies
```

## `pkill -f` kills your own shell

`pkill -f <pattern>` matches the FULL command line, including your own `bash -c "..."` when the
pattern string appears in it → the shell dies with SIGTERM (exit `-15`), aborting the rest of the
compound command. Kill by explicit PID instead, or use a pattern your shell cannot contain:

```bash
# WRONG (self-kill): pkill -f qwen25_only_daemon.py
# RIGHT: ps -eo pid,args | grep qwen25_only_daemon.py | grep -v grep | awk '{print $1}' | xargs -r kill -9
```

## Killing the cause vs the symptom

A runaway (llama-server 500%+ CPU) that respawns right after `kill -9` has a SPAWNER. Find it:
`ps -o pid,ppid,lstart,args -p <pid>` (PPID 1 = orphaned), `systemctl is-active <unit>`,
`grep -rl <script> /etc/systemd/system /etc/cron*`. The host only recovers when the spawner is
`stop`+`disable`d. Confirm: kill the child, wait ~35s, check it did not respawn.

## Real case (Aug 18–19, 2026) — one model, a family of consumers

qwen2.5:7b kept reloading on the box after every unload/`ollama stop`. Root cause was not ONE
consumer but a family: `qwen-worker.service` (auto-restarting `qwen25_only_daemon.py`),
`vera-worker.service` (zombie — deleted cwd), `searxng-name-resolver.service`,
`deep_research_loop.py`, and `meghan_alpha.py`. Killing the llama-server child never helped —
only `stop`+`disable` of each consumer service, plus repointing `searxng-name-resolver` to Groq,
released the model.

To find who is still requesting a model:
```bash
sudo ss -tnp | grep 11434        # which clients are connected to ollama
sudo journalctl -u ollama --since "3 min ago" | grep -iE "model|generate|completion|embed"  # recent requests
```
The `/completion` route (vs `/api/embed`) is the tell for a generation consumer like Meghan vs
an embeddings consumer like AnythingLLM.
