# database/db_init.py

import sqlite3
import os
import json # Import json to dump list of strings for key_takeaways
from datetime import datetime

# Define the path for our SQLite database file
DB_FILE = os.path.join(os.path.dirname(__file__), 'scaler_edtech.db')

def create_connection():
    """Create and return a database connection."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        # Enable foreign key enforcement for data integrity
        conn.execute("PRAGMA foreign_keys = ON;")
        print(f"Successfully connected to database: {DB_FILE}")
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
    return conn

def create_tables():
    """Create tables in the SQLite database."""
    conn = create_connection()
    if conn:
        cursor = conn.cursor()

        # Users Table
        # Store password_hash for security. NEVER plaintext passwords.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT NOT NULL,
                age INTEGER,
                college_university TEXT,
                professional_background TEXT,
                learning_goals TEXT, -- Store as comma-separated or JSON string
                primary_interest TEXT,
                communication_prefs TEXT, -- e.g., 'email,sms'
                registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_login DATETIME DEFAULT CURRENT_TIMESTAMP,
                has_attended_past_events BOOLEAN DEFAULT 0
            );
        """)

        # Events Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name TEXT NOT NULL,
                event_date DATETIME NOT NULL,
                event_time TEXT NOT NULL,
                join_link TEXT NOT NULL,
                instructor_name TEXT NOT NULL,
                description TEXT,
                key_takeaways TEXT, -- JSON string of list
                content_tags TEXT,  -- comma-separated tags
                status TEXT DEFAULT 'upcoming' -- 'upcoming', 'live', 'past'
            );
        """)

        # Registrations Table (Links Users to Events)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                registration_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                attendance_status TEXT DEFAULT 'registered', -- 'registered', 'attended', 'no_show', 'cancelled'
                attendance_likelihood_score REAL,
                last_communication_sent DATETIME,
                last_communication_type TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (event_id) REFERENCES events(id),
                UNIQUE (user_id, event_id) -- A user can only register for an event once
            );
        """)

        # Engagement Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS engagement_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                event_id INTEGER, -- Optional, for general engagement not tied to specific event
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                action_type TEXT NOT NULL, -- e.g., 'content_view', 'quiz_attempt', 'chat_message', 'email_opened', 'link_clicked', 'app_login'
                details TEXT, -- JSON string for specific data like {'content_id': 123, 'duration': '60s'}
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)

        # User Reminders Table (NEWLY ADDED)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                reminder_datetime DATETIME NOT NULL,
                status TEXT DEFAULT 'pending', -- 'pending', 'sent', 'failed'
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (event_id) REFERENCES events(id)
            );
        """)

        # Meeting Summaries Table (AI-generated content)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meeting_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                recording_link TEXT,
                full_transcript TEXT, -- Raw text of the meeting's transcript
                summary_text TEXT,    -- AI-generated brief summary
                key_learnings_json TEXT, -- JSON string of a list of key learnings
                action_items_json TEXT,  -- JSON string of a list of action items
                qa_highlights_json TEXT, -- JSON string of a list of Q&A pairs
                sentiment_score REAL, -- AI-generated sentiment (e.g., 0-1.0)
                topic_tags_json TEXT, -- JSON string of a list of extracted topics
                generated_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (event_id) REFERENCES events(id)
            );
        """)
        
        conn.commit()
        print("Tables created successfully!")
        conn.close()
    else:
        print("Failed to create tables. No database connection.")

def insert_initial_data():
    """Insert initial mock data into the database for testing."""
    conn = create_connection()
    if conn:
        cursor = conn.cursor()

        # Using hardcoded password hash for demo (in real app, use a strong hashing lib like bcrypt)
        # This hash corresponds to 'password123'
        # Generated using: hashlib.sha256('password123'.encode()).hexdigest()
        mock_password_hash = "ef92b7782685a08ae2406793f063174246477e7039a5316e16f31ac997970d24" 

        # --- Insert Mock Users ---
        users_data = [
            # Note: Registration date used here for has_attended_past_events simulation
            ('priya.s@example.com', mock_password_hash, 'Priya', 28, 'Indian Institute of Technology', 'Senior Data Engineer', json.dumps(['Skill Enhancement', 'Innovation']), 'Cloud Data Warehousing', 'email', datetime(2025, 7, 1, 10, 0, 0), datetime.now(), 1),
            ('rahul.g@example.com', mock_password_hash, 'Rahul', 32, 'Mumbai University', 'Marketing Professional', json.dumps(['Career Change', 'Data Science']), 'Career Growth (Data Science)', 'email,sms', datetime(2025, 7, 5, 11, 30, 0), datetime.now(), 0),
            ('sarah.k@example.com', mock_password_hash, 'Sarah', 20, 'Delhi College of Engineering', 'Student', json.dumps(['Learning Basics', 'Project Skills']), 'Data Science Basics', 'email', datetime(2025, 7, 8, 14, 0, 0), datetime.now(), 0),
            ('amit.d@example.com', mock_password_hash, 'Amit', 35, 'BITS Pilani', 'Consultant', json.dumps(['Advanced Skills', 'Problem Solving']), 'Big Data Technologies', 'email,sms', datetime(2025, 7, 12, 9, 0, 0), datetime.now(), 1),
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO users (email, password_hash, name, age, college_university, professional_background, learning_goals, primary_interest, communication_prefs, registration_date, last_login, has_attended_past_events)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, users_data)
        print("Initial users inserted (or ignored if already exist).")


        # --- Insert Mock Events ---
        # Note: Set some events in the past for summary testing, some in future.
        events_data = [
            ('Data Engineering Masterclass - Aug 16', datetime(2025, 8, 16, 10, 0, 0), '10:00 AM IST', 'https://scaler.com/event/data-engineering-masterclass-join', 'Dr. Anya Sharma', 'Deep dive into scalable data systems, pipelines, and warehouses.', json.dumps(["Master distributed processing", "Build scalable pipelines", "Understand industry case studies"]), 'data engineering, cloud, spark, hadoop', 'upcoming'),
            ('MLOps Essentials Webinar - Aug 20', datetime(2025, 8, 20, 15, 0, 0), '03:00 PM IST', 'https://scaler.com/event/mlops-webinar-join', 'Mr. Vivek Singh', 'Learn about deploying and managing ML models in production.', json.dumps(["ML model deployment", "CI/CD for ML", "Monitoring ML systems"]), 'mlops, devops, ai, machine learning, production', 'upcoming'),
            ('Python for Data Science Bootcamp', datetime(2025, 7, 10, 9, 0, 0), '09:00 AM IST', 'https://scaler.com/event/python-bootcamp-join', 'Ms. Sneha Rao', 'Master Python fundamentals and essential libraries for data analysis.', json.dumps(["Numpy basics", "Pandas for data manipulation", "Data cleaning techniques"]), 'python, data science, programming, analysis, pandas, numpy', 'past'),
            ('Cloud Computing Fundamentals', datetime(2025, 6, 25, 18, 0, 0), '06:00 PM IST', 'https://scaler.com/event/cloud-fundamentals-join', 'Dr. Rajesh Kumar', 'An introduction to core cloud computing concepts and services.', json.dumps(["Cloud services", "Cloud deployment models", "Benefits of cloud"]), 'cloud, aws, azure, gcp, infrastructure', 'past'),
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO events (event_name, event_date, event_time, join_link, instructor_name, description, key_takeaways, content_tags, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, events_data)
        print("Initial events inserted (or ignored if already exist).")

        # --- Insert Mock Registrations (Linking users to events) ---
        # Ensure user_id and event_id match what's in users and events table, respectively
        registration_data = [
            # User 1 (Priya) to upcoming Data Engineering, already attended past Python
            (1, 1, datetime(2025, 8, 1, 9, 5, 0), 'registered', 85.0), # Priya to Data Engineering Masterclass
            (1, 3, datetime(2025, 7, 1, 9, 0, 0), 'attended', 95.0), # Priya to Python for Data Science Bootcamp (past, attended)

            # User 2 (Rahul) to upcoming MLOps Webinar, no-showed past Python
            (2, 2, datetime(2025, 8, 10, 11, 20, 0), 'registered', 60.0), # Rahul to MLOps Essentials Webinar
            (2, 3, datetime(2025, 7, 5, 10, 0, 0), 'no_show', 20.0),   # Rahul to Python for Data Science Bootcamp (past, no-show)

            # User 3 (Sarah) to upcoming Data Engineering
            (3, 1, datetime(2025, 8, 9, 23, 55, 0), 'registered', 30.0), # Sarah to Data Engineering Masterclass

            # User 4 (Amit) to upcoming MLOps, also registered for past Cloud Computing
            (4, 2, datetime(2025, 8, 12, 10, 15, 0), 'registered', 90.0), # Amit to MLOps Essentials Webinar
            (4, 4, datetime(2025, 6, 15, 12, 0, 0), 'attended', 88.0), # Amit to Cloud Computing Fundamentals (past, attended)
        ]
        # Using INSERT OR REPLACE for existing user_id, event_id combinations to update status/likelihood if exists
        # In a real system, you might first check if registration exists, then UPDATE, else INSERT.
        for user_id, event_id, reg_ts, att_status, likelihood in registration_data:
            cursor.execute("""
                INSERT OR IGNORE INTO registrations (user_id, event_id, registration_timestamp, attendance_status, attendance_likelihood_score)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, event_id, reg_ts, att_status, likelihood))
        print("Initial registrations inserted (or ignored if already exist).")


        # --- Insert Mock Meeting Summaries (for past events) ---
        # event_id 3: Python for Data Science Bootcamp
        # event_id 4: Cloud Computing Fundamentals
        summary_data = [
            (3, # event_id for Python Bootcamp
             'https://example.com/recording/python-bootcamp-rec', # Mock recording link
             'The Python for Data Science Bootcamp focused on using Python for data analysis. It covered NumPy for numerical operations and Pandas for data manipulation and cleaning. The instructor, Ms. Sneha Rao, showed practical examples of handling missing data and data type conversions. Attendees asked questions about NumPy array broadcasting and common Pandas functions. Overall, the sentiment was highly positive, with attendees finding it very informative and actionable.', # Simulated full transcript
             'This masterclass provided a solid introduction to Python for data science, covering core libraries like NumPy and Pandas for data analysis. Key aspects included data cleaning and manipulation techniques.', # Brief summary
             json.dumps(["Understanding Python data types", "Basic NumPy array operations", "Data manipulation with Pandas DataFrames", "Data cleaning techniques"]), # Key learnings
             json.dumps(["Practice Pandas exercises daily", "Explore Scikit-learn for basic ML models", "Apply data cleaning methods to personal projects"]), # Action items
             json.dumps([["What is NumPy?", "NumPy is a fundamental library for numerical computing in Python, especially for arrays."], ["How to clean data efficiently with Pandas?", "Techniques like handling missing values using fillna and dropna, and type conversion were discussed."]]), # Q&A
             0.92, # Sentiment score (simulated)
             json.dumps(["python", "data science", "pandas", "numpy", "data analysis", "data cleaning"]) # Topic tags
            ),
            (4, # event_id for Cloud Computing Fundamentals
             'https://example.com/recording/cloud-fundamentals-rec', # Mock recording link
             'The Cloud Computing Fundamentals session covered the basics of cloud services, different deployment models like IaaS, PaaS, and SaaS, and the economic benefits of migrating to cloud infrastructure. Dr. Rajesh Kumar explained various service providers and their unique offerings. Questions revolved around security in cloud and hybrid cloud setups. The session was well-received, highlighting the growing importance of cloud literacy.', # Simulated full transcript
             'An introductory session to cloud computing concepts, covering various service models (IaaS, PaaS, SaaS) and deployment strategies. Emphasis was placed on the economic advantages and foundational understanding.', # Brief summary
             json.dumps(["Understanding IaaS, PaaS, SaaS", "Benefits of cloud migration", "Introduction to cloud deployment models"]), # Key learnings
             json.dumps(["Research major cloud providers (AWS, Azure, GCP)", "Explore a free tier cloud account for hands-on practice"]), # Action items
             json.dumps([["What about cloud security?", "Cloud providers handle much of the security, but shared responsibility model is key."], ["Can I use multiple clouds?", "Hybrid and multi-cloud strategies allow combining different cloud services."]]), # Q&A
             0.88, # Sentiment score (simulated)
             json.dumps(["cloud computing", "aws", "azure", "gcp", "iaas", "paas", "saas", "cloud security"]) # Topic tags
            )
        ]
        for event_id, rec_link, transcript, summary, learnings, actions, qa, sentiment, topics in summary_data:
            cursor.execute("""
                INSERT OR IGNORE INTO meeting_summaries (event_id, recording_link, full_transcript, summary_text,
                                            key_learnings_json, action_items_json, qa_highlights_json,
                                            sentiment_score, topic_tags_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (event_id, rec_link, transcript, summary, json.dumps(learnings),
                  json.dumps(actions), json.dumps(qa), sentiment, json.dumps(topics)))
        print("Initial meeting summaries inserted (or ignored if already exist).")
        
        conn.commit()
        conn.close()
    else:
        print("Failed to insert initial data. No database connection.")

# --- Main execution block ---
if __name__ == "__main__":
    if os.path.exists(DB_FILE):
        print(f"Database file '{DB_FILE}' already exists. Skipping table creation if tables are already present.")
        print("If you want to re-create tables from scratch, please delete the 'scaler_edtech.db' file manually.")
    else:
        print(f"Database file '{DB_FILE}' does not exist. Creating new database and tables...")
        create_tables()
    
    insert_initial_data() # Always attempt to insert initial data
    print("\nDatabase initialization complete!")