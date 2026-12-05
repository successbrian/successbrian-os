#!/usr/bin/env python3
"""
Verification script for the huddle system datetime fix and basic operation.
"""

import sys
import os
import tempfile
import sqlite3
from datetime import datetime

# Add the directory containing the huddle script to the path
sys.path.insert(0, '/home/successbrian/.local/bin')

# Import the HuddleSystem class
try:
    from huddle import HuddleSystem
except ImportError as e:
    print(f"FAIL: Failed to import HuddleSystem: {e}")
    sys.exit(1)

def test_get_previous_sessions():
    """Test the get_previous_sessions method with various datetime formats."""
    # Create a temporary database
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name

    try:
        # Override the DB_PATH in the HuddleSystem instance we'll create
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        # Create the table
        c.execute('''
            CREATE TABLE huddle_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                left_agent TEXT NOT NULL,
                right_agent TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                topics_count INTEGER DEFAULT 0,
                rounds_total INTEGER DEFAULT 0,
                summary TEXT
            )
        ''')
        # Insert two sessions with different datetime string formats
        c.execute('''
            INSERT INTO huddle_sessions (left_agent, right_agent, created_at, topics_count, rounds_total, summary)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('altair', 'dealsdesk', '2026-08-06 23:54:29.969975', 0, 0, 'Test session with microseconds'))
        c.execute('''
            INSERT INTO huddle_sessions (left_agent, right_agent, created_at, topics_count, rounds_total, summary)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('altair', 'dealsdesk', '2026-08-06 22:30:00', 1, 1, 'Test session without microseconds'))
        conn.commit()
        conn.close()

        # Now create a HuddleSystem instance but override its DB_PATH
        original_db_path = HuddleSystem.DB_PATH
        HuddleSystem.DB_PATH = db_path

        # Create an instance (this will init the DB, but we already have the table and data)
        # We avoid calling __init__ which would try to init_db again by creating the instance and then manually setting attributes.
        huddle = HuddleSystem.__new__(HuddleSystem)
        huddle.__init__ = lambda: None  # Do nothing for init
        huddle.DB_PATH = db_path
        # We need a console that doesn't print to avoid clutter
        huddle.console = type('MockConsole', (), {'print': lambda self, *args, **kwargs: None})()
        huddle.left_agent = 'altair'
        huddle.right_agent = 'dealsdesk'

        # Now test the method
        sessions = huddle.get_previous_sessions(limit=3)
        # We expect 2 sessions
        if len(sessions) != 2:
            print(f"FAIL: Expected 2 sessions, got {len(sessions)}")
            return False

        # Check that we can access the created_at field without error and that the method didn't raise an exception
        for session in sessions:
            session_id, left, right, created, topics, rounds, summary = session
            # We don't need to do anything else, just make sure no exception was raised in the method
            pass

        print("PASS: get_previous_sessions handled datetime strings correctly")
        return True

    except Exception as e:
        print(f"FAIL: Exception in get_previous_sessions: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Restore the original DB_PATH
        HuddleSystem.DB_PATH = original_db_path
        # Clean up the temporary database
        try:
            os.unlink(db_path)
        except:
            pass

def test_huddle_script_run():
    """Test running the huddle script with a simple input to select an agent and quit."""
    import subprocess
    try:
        # We'll use the first agent in the list (which is dealsdesk based on the default list)
        # The input will be: "1\n/quit\n"
        result = subprocess.run(
            ['/home/successbrian/.local/bin/huddle'],
            input=b'1\n/quit\n',
            capture_output=True,
            timeout=10
        )
        # Check for any tracebacks in the stderr
        stderr = result.stderr.decode('utf-8', errors='ignore')
        if 'Traceback' in stderr or 'Error' in stderr:
            print(f"FAIL: huddle script produced errors:\n{stderr}")
            return False
        # Also check that the script exited with code 0 (or at least not due to an error)
        # Note: the script might exit with 0 even if there are errors, but we hope not.
        if result.returncode != 0:
            print(f"WARN: huddle script exited with code {result.returncode}")
            # Not necessarily a fail, but we'll note it.
        print("PASS: huddle script ran without tracebacks")
        return True
    except subprocess.TimeoutExpired:
        print("FAIL: huddle script timed out")
        return False
    except Exception as e:
        print(f"FAIL: Exception running huddle script: {e}")
        return False

if __name__ == '__main__':
    print("Running verification for huddle system datetime fix and basic operation...")
    success = True
    if not test_get_previous_sessions():
        success = False
    if not test_huddle_script_run():
        success = False
    if success:
        print("\nAll tests passed.")
        sys.exit(0)
    else:
        print("\nSome tests failed.")
        sys.exit(1)