-- B92 (cycle 2347, 2026-12-14): proving-feed registration-path closure.
-- Diagnosis: project_qa.register_project is the only code writer of
-- pm_projects and it schedules proving via _schedule_proving, yet 6
-- projects registered 2026-12-09/10 arrived unfed (improvement_log
-- rows 230/233 verdicts PARTIAL; QA872 fail 2026-12-14 00:01).
-- Those rows were direct inserts bypassing register_project.
-- Fix: schedule proving in the database on ANY pm_projects insert,
-- mirroring _schedule_proving exactly (idempotent; register_project's
-- own call then no-ops). Selftest keys skipped, as in _schedule_proving.
CREATE OR REPLACE FUNCTION successbrian_os.schedule_proving_on_project_insert()
RETURNS trigger AS $$
DECLARE
    v_kind text := CASE WHEN NEW.project_key LIKE 'fix-%' THEN 'fix' ELSE 'build' END;
    v_intent text := btrim(coalesce(nullif(btrim(coalesce(NEW.description,'')),''), NEW.title, ''));
BEGIN
    IF NEW.project_key LIKE '%selftest%' THEN
        RETURN NEW;
    END IF;
    INSERT INTO successbrian_os.improvement_log
        (agent, kind, project_ref, title, what_changed, intent, check_due_at)
    SELECT 'proving-trigger', v_kind, NEW.project_key, NEW.title, NEW.title,
           v_intent, now() + interval '7 days'
    WHERE NOT EXISTS (SELECT 1 FROM successbrian_os.improvement_log
                      WHERE project_ref = NEW.project_key);
    INSERT INTO atlas.nodes (node_key, node_type, name, status, details)
    SELECT 'task:verify:' || NEW.project_key, 'atlas_task',
           'Verify build/fix against its claim: ' || NEW.title, 'queued',
           jsonb_build_object(
               'kind', 'proving-verification', 'owner', 'atlas',
               'project_ref', NEW.project_key, 'intent', v_intent,
               'due', 'registration + 7 days (improvement_log check_due_at)',
               'found_by', 'pm_projects proving trigger (B92)')
    WHERE NOT EXISTS (SELECT 1 FROM atlas.nodes
                      WHERE node_key = 'task:verify:' || NEW.project_key);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS pm_projects_schedule_proving ON successbrian_os.pm_projects;
CREATE TRIGGER pm_projects_schedule_proving
    AFTER INSERT ON successbrian_os.pm_projects
    FOR EACH ROW EXECUTE FUNCTION successbrian_os.schedule_proving_on_project_insert();
