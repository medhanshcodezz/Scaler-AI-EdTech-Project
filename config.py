# config.py

import datetime

# --- Masterclass Details ---
# This dictionary holds static information about our key event
# In a real app, this would primarily come from our 'events' table in the DB,
# but keeping it here helps personalized_reminders and chatbot demo logic consistency.
CLASS_DETAILS = {
    'name': 'Data Engineering Masterclass',
    'date_str': 'Saturday, August 16, 2025',
    'time_str': '10:00 AM IST',
    'join_link': 'https://scaler.com/event/data-engineering-masterclass-join',
    'key_takeaways': [
        "Master distributed data processing",
        "Build scalable data pipelines",
        "Understand real-world industry case studies"
    ],
    'instructor_name': 'Dr. Anya Sharma'
}

# Define the actual class datetime object for calculations for the main masterclass
CLASS_DATETIME = datetime.datetime(2025, 8, 16, 10, 0, 0)

# --- Mock User Data (for personalized_reminders.py's internal consistency) ---
# This data is separate from the DB users, used internally by personalized_reminders
# logic to provide predictable inputs for its rule-based AI function's demonstration.
# DO NOT CONFUSE WITH REAL USERS IN DB.
MOCK_DEMO_USERS = [
    {
        'user_id': 'MOCK001', 
        'name': 'Priya (Demo)',
        'email': 'priya.s@demounset.com',
        'registration_timestamp': datetime.datetime(2025, 8, 1, 9, 0, 0),
        'lead_source': 'Direct Search',
        'primary_interest': 'Cloud Data Warehousing',
        'professional_background': 'Senior Data Engineer',
        'city': 'Bengaluru',
        'has_attended_past_events': True,
        'last_login_days_ago': 2 
    },
    {
        'user_id': 'MOCK002',
        'name': 'Rahul (Demo)',
        'email': 'rahul.g@demounset.com',
        'registration_timestamp': datetime.datetime(2025, 8, 6, 14, 15, 0),
        'lead_source': 'LinkedIn Ad',
        'primary_interest': 'Career Growth (Data Science)',
        'professional_background': 'Marketing Professional',
        'city': 'Mumbai',
        'has_attended_past_events': False,
        'last_login_days_ago': 7 
    },
    {
        'user_id': 'MOCK003',
        'name': 'Sarah (Demo)',
        'email': 'sarah.k@demounset.com',
        'registration_timestamp': datetime.datetime(2025, 8, 9, 23, 50, 0),
        'lead_source': 'Facebook Ad',
        'primary_interest': 'Data Science Basics',
        'professional_background': 'Student',
        'city': 'Delhi',
        'has_attended_past_events': False,
        'last_login_days_ago': 15
    },
    {
        'user_id': 'MOCK004',
        'name': 'Amit (Demo)',
        'email': 'amit.d@demounset.com',
        'registration_timestamp': datetime.datetime(2025, 8, 10, 11, 0, 0),
        'lead_source': 'Referral',
        'primary_interest': 'Big Data Technologies',
        'professional_background': 'Consultant',
        'city': 'Hyderabad',
        'has_attended_past_events': True,
        'last_login_days_ago': 1 
    }
]


# --- Simulated Pre-Class Content Library (for AI recommendation in reminders) ---
# In a real system, this would be a large database of content from which AI selects.
PRE_CLASS_CONTENT = {
    'Cloud Data Warehousing': {
        'title': 'Quick Guide to Cloud Data Warehousing',
        'link': 'https://scaler.com/blog/cloud-data-warehousing-intro',
        'type': 'Article',
        'duration': '5 min read'
    },
    'Career Growth (Data Science)': {
        'title': 'Transitioning to Data Science: A Roadmap',
        'link': 'https://scaler.com/video/data-science-career-roadmap',
        'type': 'Video',
        'duration': '8 min'
    },
    'Data Science Basics': {
        'title': 'What is Data Science? Basics Explained',
        'link': 'https://scaler.com/blog/data-science-for-beginners',
        'type': 'Article',
        'duration': '7 min read'
    },
    'Big Data Technologies': {
        'title': 'Introduction to Apache Spark',
        'link': 'https://scaler.com/video/apache-spark-intro',
        'type': 'Video',
        'duration': '10 min'
    },
    'MLOps': { # Add MLOps content for the new primary interest
        'title': 'MLOps: Bridging the Gap from Model to Production',
        'link': 'https://scaler.com/blog/mlops-intro',
        'type': 'Article',
        'duration': '12 min read'
    },
    'Python Programming': {
        'title': 'Advanced Python Concepts for Data Scientists',
        'link': 'https://scaler.com/video/advanced-python',
        'type': 'Video',
        'duration': '15 min'
    },
    'Other': { # Fallback content
        'title': 'Top 5 Skills Every Developer Needs',
        'link': 'https://scaler.com/blog/general-skills',
        'type': 'Article',
        'duration': '6 min read'
    }
}

# --- Social Proof Data (Simulated - in a real scenario, this would be dynamic from DB/Analytics) ---
SOCIAL_PROOF_DATA = {
    'Bengaluru': 55,
    'Mumbai': 30,
    'Delhi': 40,
    'Hyderabad': 20,
    'Student': 25,
    'Software Engineer': 18,
    'Data Analyst': 10,
    'Marketing Professional': 5,
    'Consultant': 8,
    'Other': 15, # Fallback
    'Cloud Data Warehousing': 80,
    'Career Growth (Data Science)': 65,
    'Data Science Basics': 70,
    'Big Data Technologies': 45,
    'MLOps': 22,
    'Python Programming': 38
}