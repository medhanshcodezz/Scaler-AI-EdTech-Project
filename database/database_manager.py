# database/database_manager.py

import sqlite3
import os
import json # For handling JSON strings in DB (key_takeaways, etc.)
from datetime import datetime

# Define the path for our SQLite database file
DB_FILE = os.path.join(os.path.dirname(__file__), 'scaler_edtech.db')

def get_db_connection():
    """Create and return a database connection with row_factory for easy dict access."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row # This allows us to access columns by name
        conn.execute("PRAGMA foreign_keys = ON;") # Enable foreign key enforcement
    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        # In a real app, you'd log this and potentially exit or raise specific error
    return conn

# --- User Management Functions ---
def create_user(email, password_hash, name, age=None, college_university=None,
                professional_background=None, learning_goals=None,
                primary_interest=None, communication_prefs='email'):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (email, password_hash, name, age, college_university,
                                 professional_background, learning_goals, primary_interest,
                                 communication_prefs)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (email, password_hash, name, age, college_university,
                  professional_background, learning_goals, primary_interest,
                  communication_prefs))
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError:
            print(f"Error: User with email {email} already exists.")
            return None # Indicate email already exists
        except sqlite3.Error as e:
            print(f"Error creating user: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def get_user_by_email(email):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()
            # Convert Row object to dictionary for easier use if needed later
            return dict(user) if user else None
        except sqlite3.Error as e:
            print(f"Error getting user by email: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def get_user_by_id(user_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            return dict(user) if user else None
        except sqlite3.Error as e:
            print(f"Error getting user by ID: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def update_user_last_login(user_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", (datetime.now(), user_id))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating last login for user {user_id}: {e}")
            return False
        finally:
            if conn: conn.close()
    return False

# --- Event Management Functions ---
def get_all_events(status=None):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            if status:
                cursor.execute("SELECT * FROM events WHERE status = ? ORDER BY event_date ASC", (status,))
            else:
                cursor.execute("SELECT * FROM events ORDER BY event_date ASC")
            events = cursor.fetchall()
            # Convert Row objects to list of dictionaries
            return [dict(event) for event in events]
        except sqlite3.Error as e:
            print(f"Error getting all events: {e}")
            return []
        finally:
            if conn: conn.close()
    return []

def get_event_by_id(event_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM events WHERE id = ?", (event_id,))
            event = cursor.fetchone()
            return dict(event) if event else None
        except sqlite3.Error as e:
            print(f"Error getting event by ID: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

# --- Registration Management Functions ---
def register_user_for_event(user_id, event_id, likelihood_score=None):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO registrations (user_id, event_id, attendance_likelihood_score)
                VALUES (?, ?, ?)
            """, (user_id, event_id, likelihood_score))
            conn.commit()
            reg_id = cursor.lastrowid
            return reg_id
        except sqlite3.IntegrityError:
            print(f"User {user_id} is already registered for event {event_id}.")
            return None
        except sqlite3.Error as e:
            print(f"Error registering user {user_id} for event {event_id}: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def get_user_registrations(user_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT r.*, e.event_name, e.event_date, e.event_time, e.join_link, e.instructor_name, e.description, e.key_takeaways, e.content_tags
                FROM registrations r
                JOIN events e ON r.event_id = e.id
                WHERE r.user_id = ?
                ORDER BY e.event_date DESC
            """, (user_id,))
            registrations = cursor.fetchall()
            return [dict(reg) for reg in registrations]
        except sqlite3.Error as e:
            print(f"Error getting registrations for user {user_id}: {e}")
            return []
        finally:
            if conn: conn.close()
    return []

def update_registration_status(registration_id, status):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE registrations SET attendance_status = ? WHERE id = ?", (status, registration_id))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating status for registration {registration_id}: {e}")
            return False
        finally:
            if conn: conn.close()
    return False

# --- User Reminders Functions --- (NEWLY ADDED & Confirmed)
def set_user_reminder(user_id, event_id, reminder_datetime):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO user_reminders (user_id, event_id, reminder_datetime)
                VALUES (?, ?, ?)
            """, (user_id, event_id, reminder_datetime))
            conn.commit()
            reminder_id = cursor.lastrowid
            return reminder_id
        except sqlite3.IntegrityError:
            print(f"User {user_id} already has a reminder set for event {event_id} at that time.")
            return None
        except sqlite3.Error as e:
            print(f"Error setting reminder for user {user_id}, event {event_id}: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def get_user_reminders_for_event(user_id, event_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM user_reminders
                WHERE user_id = ? AND event_id = ?
                ORDER BY reminder_datetime ASC
            """, (user_id, event_id))
            reminders = cursor.fetchall()
            return [dict(rem) for rem in reminders]
        except sqlite3.Error as e:
            print(f"Error getting reminders for user {user_id}, event {event_id}: {e}")
            return []
        finally:
            if conn: conn.close()
    return []

def get_pending_reminders(current_datetime):
    """Fetches reminders that are 'pending' and whose reminder_datetime has passed or is imminent."""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ur.*, u.email, u.name, e.event_name, e.join_link, e.event_date, e.event_time
                FROM user_reminders ur
                JOIN users u ON ur.user_id = u.id
                JOIN events e ON ur.event_id = e.id
                WHERE ur.status = 'pending' AND ur.reminder_datetime <= ?
                ORDER BY ur.reminder_datetime ASC
            """, (current_datetime,))
            reminders = cursor.fetchall()
            return [dict(rem) for rem in reminders]
        except sqlite3.Error as e:
            print(f"Error fetching pending reminders: {e}")
            return []
        finally:
            if conn: conn.close()
    return []

def update_reminder_status(reminder_id, status):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE user_reminders SET status = ? WHERE id = ?", (status, reminder_id))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error updating reminder status {reminder_id}: {e}")
            return False
        finally:
            if conn: conn.close()
    return False

# --- Meeting Summary Functions --- (Confirmed)
def get_meeting_summary(event_id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM meeting_summaries WHERE event_id = ?", (event_id,))
            summary = cursor.fetchone()
            if summary:
                # Load JSON strings back into Python objects
                summary_dict = dict(summary)
                # Safely load JSON, default to empty list if not present or error
                summary_dict['key_learnings'] = json.loads(summary_dict.get('key_learnings_json', '[]'))
                summary_dict['action_items'] = json.loads(summary_dict.get('action_items_json', '[]'))
                summary_dict['qa_highlights'] = json.loads(summary_dict.get('qa_highlights_json', '[]'))
                summary_dict['topic_tags'] = json.loads(summary_dict.get('topic_tags_json', '[]'))
                
                # Remove original JSON string fields if desired to clean up dict
                summary_dict.pop('key_learnings_json', None)
                summary_dict.pop('action_items_json', None)
                summary_dict.pop('qa_highlights_json', None)
                summary_dict.pop('topic_tags_json', None)

                return summary_dict
            return None
        except sqlite3.Error as e:
            print(f"Error getting meeting summary for event {event_id}: {e}")
            return None
        finally:
            if conn: conn.close()
    return None

def insert_meeting_summary(event_id, recording_link, full_transcript, summary_text,
                           key_learnings, action_items, qa_highlights, sentiment_score, topic_tags):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO meeting_summaries (event_id, recording_link, full_transcript, summary_text,
                                            key_learnings_json, action_items_json, qa_highlights_json,
                                            sentiment_score, topic_tags_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (event_id, recording_link, full_transcript, summary_text,
                  json.dumps(key_learnings), json.dumps(action_items), # Dump Python objects to JSON strings for DB storage
                  json.dumps(qa_highlights), sentiment_score, json.dumps(topic_tags)))
            conn.commit()
            summary_id = cursor.lastrowid
            return summary_id
        except sqlite3.IntegrityError:
            print(f"Meeting summary for event {event_id} already exists (skipping insert).")
            return None
        except sqlite3.Error as e:
            print(f"Error inserting meeting summary: {e}")
            return None
        finally:
            if conn: conn.close()
    return None


# --- Main Test Block (For standalone testing of this module's functions) ---
if __name__ == "__main__":
    print("--- Testing Database Manager ---")

    # This part assumes db_init.py has already been run once to set up tables and initial data
    # If not, uncomment the following and ensure db_init is imported correctly (not recommended here for circularity)
    # from db_init import create_tables, insert_initial_data
    # create_tables()
    # insert_initial_data() 

    # Test get user
    user = get_user_by_email('priya.s@example.com')
    if user:
        print(f"\nFetched user: {user['name']}, ID: {user['id']}, Email: {user['email']}")
        update_user_last_login(user['id'])

        # Test user registrations
        priya_regs = get_user_registrations(user['id'])
        print(f"\nRegistrations for {user['name']}:")
        for reg in priya_regs:
            print(f"  - Event: {reg['event_name']} ({reg['event_date'].split(' ')[0]}), Status: {reg['attendance_status']}")
            
        # Test getting a past event's summary
        past_events = [e for e in get_all_events() if e['status'] == 'past']
        if past_events:
            # Sort past events by date descending to get the most recent one first
            past_events.sort(key=lambda x: datetime.strptime(x['event_date'].split('.')[0], '%Y-%m-%d %H:%M:%S'), reverse=True)
            past_event_id = past_events[0]['id']
            summary = get_meeting_summary(past_event_id)
            if summary:
                print(f"\nMeeting Summary for {past_events[0]['event_name']}:")
                print(f"  Summary: {summary['summary_text']}")
                print(f"  Key Learnings: {summary['key_learnings']}")
                print(f"  Action Items: {summary['action_items']}")
                print(f"  Q&A Highlights: {summary['qa_highlights']}")
                print(f"  Topics: {summary['topic_tags']}")
            else:
                print(f"No summary found for past event ID {past_event_id}")
        else:
            print("No past events found in DB to test summaries.")
    else:
        print("Priya (example user) not found, ensure db_init.py was run.")

    # Test adding a custom reminder
    if user:
        upcoming_events_from_db = [e for e in get_all_events() if e['status'] == 'upcoming']
        if upcoming_events_from_db:
            test_event_id = upcoming_events_from_db[0]['id']
            # Set reminder 1 hour from now for testing
            test_reminder_time = datetime.now() + timedelta(minutes=60)
            print(f"\nAttempting to set reminder for user {user['id']} event {upcoming_events_from_db[0]['event_name']} at {test_reminder_time}")
            reminder_id = set_user_reminder(user['id'], test_event_id, test_reminder_time)
            if reminder_id:
                print(f"Reminder set successfully with ID: {reminder_id}")
                reminders_for_event = get_user_reminders_for_event(user['id'], test_event_id)
                print(f"Reminders for this event: {reminders_for_event}")
                # Fetch pending reminders if time has passed
                pending = get_pending_reminders(datetime.now() + timedelta(minutes=5))
                print(f"Pending reminders (if time is near): {pending}")
            else:
                print("Failed to set reminder or it already exists.")
        else:
            print("No upcoming events in DB to test setting reminder.")


    print("\n--- Database Manager Testing Complete ---")