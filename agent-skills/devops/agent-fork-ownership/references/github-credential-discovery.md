# GitHub Credential Discovery (this box)

When GitHub auth "should exist" but `gh auth status` says not logged in, work this
checklist in order. Proven 2026-09-14.

1. `gh auth status` — the single source of truth for gh CLI auth.
2. Env vars: `env | grep -iE 'github|gh_|git_token|ghp_'` (redact values).
3. gh config: `cat ~/.config/gh/hosts.yml` (look for oauth_token).
4. Git creds: `cat ~/.git-credentials` and `~/.netrc` (look for github.com entries).
5. `.env`: `cat ~/.hermes/.env | grep -iE 'github|token'`.
6. SSH keys: `ls ~/.ssh/*.pub` — read the trailing comment of each to identify the
   intended account (e.g. `aiprofits@dealsdesk`, `successbrian@K11-ALPHA`).
7. Fingerprint match: `ssh-keygen -lf ~/.ssh/<key>.pub` — the SHA256:... is what the
   GitHub settings/keys page shows, so you can confirm which key maps to which account.
8. Live test: `ssh -T git@github.com` (and `-i <key>` per key). "Hi <username>!" = that
   key is authorized; "Permission denied (publickey)" = not registered.
9. Username from email: `curl -s "https://api.github.com/search/users?q=<email>+in:email"`
   may return nothing if the email is private. Fallback: probe candidates with
   `gh api users/<candidate>` until one returns a `login`.
10. Git identity: `git config --global user.name/user.email` — often a placeholder
    (e.g. `successbrian@example.com`), not the real account.

Key finding this session: three SSH keys existed but ALL returned "Permission denied" —
they existed on disk but were never registered on GitHub. The fix was Brian adding the
`id_ed25519.pub` key (fingerprint SHA256:mkCNqvBy8PmrC+WLc+IgYSxwxpuoAZHQWpwNidgEBHk) to
the `successbrian` account, plus a classic PAT for `gh auth login --with-token`.

Do NOT conclude "no access" until steps 1-10 are exhausted; and when keys are denied,
the fix is account-side (register the .pub), not local.
