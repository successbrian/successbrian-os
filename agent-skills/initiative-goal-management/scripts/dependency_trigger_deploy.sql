-- Dependency validation trigger for sbostasks dependency_ids column
-- Ensures: (1) all dependency_ids reference existing tasks, (2) active/done tasks
-- have all their dependencies completed.
CREATE OR REPLACE FUNCTION validate_dependency_ids()
RETURNS TRIGGER AS $$
DECLARE
    dep_id BIGINT;
    dep_status TEXT;
    missing_ids BIGINT[];
    uncompleted_ids BIGINT[];
BEGIN
    IF TG_TABLE_NAME = 'sbostasks' THEN
        -- Check 1: all dependency_ids must reference existing tasks
        missing_ids := '{}';
        FOREACH dep_id IN ARRAY NEW.dependency_ids LOOP
            IF NOT EXISTS (SELECT 1 FROM sbostasks WHERE id = dep_id) THEN
                missing_ids := array_append(missing_ids, dep_id);
            END IF;
        END LOOP;

        IF array_length(missing_ids, 1) > 0 THEN
            RAISE EXCEPTION 'Dependency validation failed: IDs % do not exist in sbostasks', missing_ids;
        END IF;

        -- Check 2: if status is active or done, all dependencies must be done
        IF NEW.status IN ('active', 'done', 'completed') THEN
            uncompleted_ids := '{}';
            FOREACH dep_id IN ARRAY NEW.dependency_ids LOOP
                SELECT status INTO dep_status FROM sbostasks WHERE id = dep_id;
                IF dep_status IS DISTINCT FROM 'done' THEN
                    uncompleted_ids := array_append(uncompleted_ids, dep_id);
                END IF;
            END LOOP;

            IF array_length(uncompleted_ids, 1) > 0 THEN
                RAISE EXCEPTION 'Dependency validation failed: dependencies % are not completed', uncompleted_ids;
            END IF;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Drop old trigger if it exists (same event, will be replaced by new one)
DROP TRIGGER IF EXISTS trg_sbostasks_dependency_validate ON sbostasks;

CREATE TRIGGER trg_sbostasks_dependency_validate
    BEFORE INSERT OR UPDATE OF status, dependency_ids ON sbostasks
    FOR EACH ROW EXECUTE FUNCTION validate_dependency_ids();
