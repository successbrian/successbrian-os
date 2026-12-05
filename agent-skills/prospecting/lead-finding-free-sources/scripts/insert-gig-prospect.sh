#!/bin/bash
# Script to insert a gig worker prospect into PostgreSQL database
# Usage: ./insert-gig-prospect.sh "FirstName" "LastName" "email"

FIRST_NAME="$1"
LAST_NAME="$2"  
EMAIL="$3"
SOURCE="gig-scout"
TAG="gig_worker"

if [ -z "$FIRST_NAME" ] || [ -z "$LAST_NAME" ] || [ -z "$EMAIL" ]; then
    echo "Usage: $0 \"FirstName\" \"LastName\" \"email\""
    exit 1
fi

# Check if person exists
EXISTING=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='$FIRST_NAME' AND last_name='$LAST_NAME' AND source='$SOURCE' LIMIT 1;")

if [ -z "$EXISTING" ]; then
    # Insert person
    psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('$FIRST_NAME','$LAST_NAME','$SOURCE',ARRAY['$TAG'],'new');"
    
    # Get person ID
    PERSON_ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='$FIRST_NAME' AND last_name='$LAST_NAME' AND source='$SOURCE' LIMIT 1;")
else
    PERSON_ID="$EXISTING"
fi

# Insert email with conflict handling
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES ($PERSON_ID,'$EMAIL','$SOURCE') ON CONFLICT DO NOTHING;"

# Verify email was inserted
EMAIL_CHECK=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT email FROM people.emails WHERE person_id=$PERSON_ID AND source='$SOURCE';")

if [ -z "$EMAIL_CHECK" ]; then
    echo "Email not inserted, retrying without conflict handling..."
    psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES ($PERSON_ID,'$EMAIL','$SOURCE');"
fi

echo "Inserted: $FIRST_NAME $LAST_NAME (ID: $PERSON_ID, Email: $EMAIL)"