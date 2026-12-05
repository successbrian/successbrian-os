-- Business Credit Prospect Verification Template
-- Use this pattern to verify prospect inserts before proceeding

-- 1. Insert the person record
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('$FIRST_NAME','$LAST_NAME','credit-scout',ARRAY['business_credit'],'new');

-- 2. Immediately verify the insert worked and get the ID
SELECT id FROM people.people 
WHERE first_name='$FIRST_NAME' AND last_name='$LAST_NAME' 
AND source='credit-scout' AND tags @> ARRAY['business_credit']
LIMIT 1;

-- 3. If the above returns an ID, insert the email
-- (Replace $ID with the actual ID from step 2, or use subquery)
INSERT INTO people.emails (person_id,email,source)
VALUES ( (SELECT id FROM people.people 
          WHERE first_name='$FIRST_NAME' AND last_name='$LAST_NAME' 
          AND source='credit-scout' AND tags @> ARRAY['business_credit']
          LIMIT 1),
         '$EMAIL',
         'credit-scout')
ON CONFLICT DO NOTHING;

-- 4. Final verification
SELECT p.id, p.first_name, p.last_name, e.email
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.first_name='$FIRST_NAME' AND p.last_name='$LAST_NAME'
AND p.source='credit-scout' AND p.tags @> ARRAY['business_credit'];