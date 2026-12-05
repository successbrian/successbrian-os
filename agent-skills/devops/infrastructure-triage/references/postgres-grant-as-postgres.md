# PostgreSQL Permission Fix: Granting as postgres User

**Problem**: Tables in `ecosystem_central` are owned by `postgres` user. The `successbrian` role lacks privileges (SELECT, INSERT, UPDATE, USAGE on sequences). Standard `GRANT` from `successbrian` session fails with "no privileges were granted".

**Root cause**: Table owner is `postgres`, not `successbrian`. Only the owner (or superuser) can grant privileges.

**Fix**: Run GRANT as `postgres` user via sudo:
```bash
sudo -u postgres psql -d ecosystem_central -c "
  GRANT SELECT, UPDATE ON public.intel_buffer TO successbrian;
  GRANT INSERT ON public.successbrian_outbox TO successbrian;
  GRANT USAGE ON SEQUENCE intel_buffer_id_seq TO successbrian;
  GRANT USAGE ON SEQUENCE successbrian_outbox_id_seq TO successbrian;
"
```

**Pattern for any table**:
```bash
# Check owner first
psql -d ecosystem_central -c "SELECT schemaname, tablename, tableowner FROM pg_tables WHERE tablename='<table>';"

# Grant as postgres
sudo -u postgres psql -d ecosystem_central -c "
  GRANT <privileges> ON <schema>.<table> TO successbrian;
  GRANT USAGE ON SEQUENCE <seq_name> TO successbrian;
"
```

**Common sequences to grant** (check with `\d <table>`):
- `<table>_id_seq` for serial/bigserial PK
- Any custom sequence names

**Verification**:
```bash
psql -d ecosystem_central -c "\dp <schema>.<table>"
# Should show successbrian with appropriate privileges (arwdDxt for tables, U for sequences)
```

**Note**: This is a one-time setup per table. After grants, `successbrian` can operate normally from cron/scripts.