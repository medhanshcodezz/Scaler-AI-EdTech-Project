# app.py

import streamlit as st
import sys
import os
import hashlib # For password hashing (basic for demo)
import json    # For handling JSON strings from DB
from datetime import datetime, timedelta # Import timedelta for reminder logic

# --- IMPORTANT: PATH SETUP FOR IMPORTS ---
# Get the absolute path of the directory containing this script (app.py)
project_root = os.path.dirname(os.path.abspath(__file__))

# Add the root directory and its sub-folders (src, database, services) to sys.path
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'src'))
sys.path.insert(0, os.path.join(project_root, 'database'))
sys.path.insert(0, os.path.join(project_root, 'services')) # Crucial for communication_manager import
# --- END PATH SETUP ---


# --- CORE IMPORTS ---
# Import our functions and modules from specific files
try:
    from personalized_reminders import predict_attendance_likelihood, generate_personalized_reminder
    from chatbot_prototype import get_chatbot_response
    import database_manager as db
    from communication_manager import send_email # New: Import send_email function
    from config import CLASS_DETAILS, MOCK_DEMO_USERS, PRE_CLASS_CONTENT # Also import PRE_CLASS_CONTENT from config
except Exception as e:
    st.error(f"FATAL ERROR: Could not load core modules. "
             f"Please ensure all project folders (src, database, services) are correctly placed, "
             f"and 'config.py' is in the root. "
             f"Error: {e}")
    st.exception(e) # Display full traceback on app page
    st.stop() # Stop the app if core imports fail completely


# --- Hashing function for passwords (Simplified for Demo, use bcrypt in production!) ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- Streamlit App Configuration ---
st.set_page_config(
    page_title="Scaler AI EdTech Conversion Funnel",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Session State Management ---
# Initialize all session state variables at the beginning
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user_id' not in st.session_state:
    st.session_state.current_user_id = None
if 'current_user_data' not in st.session_state:
    st.session_state.current_user_data = None
if 'last_sent_join_email_content' not in st.session_state:
    st.session_state.last_sent_join_email_content = None
if 'last_sent_custom_reminder_content' not in st.session_state:
    st.session_state.last_sent_custom_reminder_content = None
if 'chatbot_messages' not in st.session_state: # Ensure chatbot messages are initialized always
    st.session_state.chatbot_messages = []


# --- UI Components for Auth ---
def show_login_signup_page():
    st.title("Welcome to Scaler EdTech!")
    st.subheader("Login or Sign Up to unlock your personalized learning journey.")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1: # Login Tab
        st.subheader("Existing User Login")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", key="login_btn"):
            try:
                user = db.get_user_by_email(login_email)
                if user and user['password_hash'] == hash_password(login_password):
                    st.session_state.logged_in = True
                    st.session_state.current_user_id = user['id']
                    st.session_state.current_user_data = user # Store full user data
                    db.update_user_last_login(user['id']) # Update last login timestamp
                    st.success(f"Welcome back, {user['name']}!")
                    st.rerun() # Rerun to switch to dashboard
                else:
                    st.error("Invalid email or password.")
            except Exception as e:
                st.error(f"An error occurred during login: {e}")

    with tab2: # Sign Up Tab
        st.subheader("New User Sign Up")
        signup_name = st.text_input("Your Name", key="signup_name")
        signup_email = st.text_input("Email Address", key="signup_email")
        signup_password = st.text_input("Create Password", type="password", key="signup_password1")
        signup_password_confirm = st.text_input("Confirm Password", type="password", key="signup_password2")

        st.markdown("---")
        st.write("Tell us a bit about yourself:")
        signup_age = st.number_input("Age (Optional)", min_value=1, max_value=100, value=None, key="signup_age", format="%d") 
        signup_college = st.text_input("College/University (Optional)", key="signup_college")
        
        professional_options = ["Student", "Software Engineer", "Data Analyst", "Marketing Professional", "Consultant", "Other"]
        signup_professional_bg = st.selectbox("Professional Background (Optional)", options=[""] + professional_options, key="signup_prof_bg")

        learning_goals_options = ["Career Change", "Skill Enhancement", "Job Search", "Learning Basics", "Project Skills", "Innovation", "Problem Solving", "Other"]
        signup_learning_goals = st.multiselect("Your Learning Goals (Optional)", learning_goals_options, key="signup_goals")

        primary_interest_options = ["Cloud Data Warehousing", "Career Growth (Data Science)", "Data Science Basics", "Big Data Technologies", "MLOps", "Python Programming", "Other"]
        signup_primary_interest = st.selectbox("Your Primary Interest (Optional)", options=[""] + primary_interest_options, key="signup_interest")
        
        comm_prefs_options = ["email", "sms"]
        signup_comm_prefs = st.multiselect("Preferred Communication Channels (Optional)", comm_prefs_options, default=["email"], key="signup_comm_prefs")


        if st.button("Sign Up", key="signup_btn"):
            try:
                if not signup_name or not signup_email or not signup_password or not signup_password_confirm:
                    st.error("Please fill in Name, Email, and Password.")
                elif signup_password != signup_password_confirm:
                    st.error("Passwords do not match.")
                elif len(signup_password) < 6:
                    st.error("Password must be at least 6 characters long.")
                else:
                    hashed_pw = hash_password(signup_password)
                    user_id = db.create_user(
                        email=signup_email,
                        password_hash=hashed_pw,
                        name=signup_name,
                        age=signup_age,
                        college_university=signup_college if signup_college else None,
                        professional_background=signup_professional_bg if signup_professional_bg else None,
                        learning_goals=", ".join(signup_learning_goals) if signup_learning_goals else None,
                        primary_interest=signup_primary_interest if signup_primary_interest else None,
                        communication_prefs=",".join(signup_comm_prefs) if signup_comm_prefs else 'email'
                    )
                    if user_id:
                        st.success("Account created successfully! Please log in.")
                        st.session_state.logged_in = False
                        st.rerun()
                    else:
                        st.error("Failed to create account. Email might already be registered.")
            except Exception as e:
                st.error(f"An error occurred during signup: {e}")

# --- Logout Functionality ---
def logout():
    st.session_state.logged_in = False
    st.session_state.current_user_id = None
    st.session_state.current_user_data = None
    st.session_state.chatbot_messages = [] # Clear chatbot history on logout
    st.success("You have been logged out.")
    st.rerun()

# --- Main App Logic (After Login) ---
def show_main_app():
    user = st.session_state.current_user_data

    st.sidebar.title(f"Welcome, {user['name']}!")
    st.sidebar.button("Logout", on_click=logout)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Project Goal:** Increase live masterclass joining percentage.")
    st.sidebar.markdown("**Core AI Concept:** Proactive, Personalized, AI-Driven Nurturing & Value Reinforcement.")

    demo_choice = st.sidebar.radio(
        "Explore the Platform:",
        ("Your Personalized Dashboard", "Personalized Reminders Demo", "AI-Powered Chatbot", "Previous Meeting Summaries", "Set Custom Reminders")
    )
    
    try: # Start try-except for the main app content
        # --- Dashboard View ---
        if demo_choice == "Your Personalized Dashboard":
            st.header(f"👋 Welcome to Your Scaler Dashboard, {user['name']}!")
            st.markdown("Your central hub for upcoming masterclasses and personalized learning.")

            st.subheader("Upcoming Masterclasses:")
            all_events = db.get_all_events(status='upcoming')
            upcoming_events_filtered = []
            for event in all_events:
                event_datetime_str = event['event_date'].split('.')[0] 
                try:
                    event_dt_obj = datetime.strptime(event_datetime_str, '%Y-%m-%d %H:%M:%S')
                    # Filter events where the event datetime is strictly after the current time
                    if event_dt_obj > datetime.now(): 
                        upcoming_events_filtered.append(event)
                except ValueError:
                    st.warning(f"Could not parse date for event: {event['event_name']}")
            
            if upcoming_events_filtered:
                for event in upcoming_events_filtered:
                    all_user_regs = db.get_user_registrations(user['id'])
                    is_registered_for_event = any(reg['event_id'] == event['id'] for reg in all_user_regs)

                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"### {event['event_name']}")
                        st.write(f"**Instructor:** {event['instructor_name']}")
                        st.write(f"**Date:** {event['event_date'].split(' ')[0]}, **Time:** {event['event_time']}")
                        try:
                            key_takeaways_list = json.loads(event['key_takeaways'])
                            st.markdown(f"**What you'll learn:** {', '.join(key_takeaways_list)}")
                        except (json.JSONDecodeError, TypeError):
                            st.markdown(f"**What you'll learn:** {event['key_takeaways']}")

                    with col2:
                        st.markdown(f"<br>", unsafe_allow_html=True) # Spacer
                        if not is_registered_for_event:
                            if st.button(f"Register for {event['event_name'].split('-')[0]}", key=f"register_{event['id']}"):
                                reg_id = db.register_user_for_event(user['id'], event['id'], likelihood_score=50.0)
                                if reg_id:
                                    st.success(f"You've successfully registered for {event['event_name']}!")
                                    st.rerun()
                                else:
                                    st.error("Failed to register. You might already be registered for this event.")
                        else:
                            st.success("✅ Registered!")
                            if st.button(f"Join Now: {event['event_name'].split('-')[0]}", key=f"join_{event['id']}"):
                                join_email_subject = f"Your {event['event_name']} is LIVE! Join Now!"
                                join_email_body = f"""
                                <html>
                                    <body>
                                        <p>Hi {user['name']},</p>
                                        <p>The <strong>{event['event_name']}</strong> is LIVE now!</p>
                                        <p>Don't miss out. Join instantly here: <a href="{event['join_link']}" target="_blank">Join the Masterclass!</a></p>
                                        <p>See you in the session!</p>
                                        <p>The Scaler Team</p>
                                    </body>
                                </html>
                                """
                                # Store the content in session_state regardless of send success for display
                                st.session_state.last_sent_join_email_content = join_email_body 
                                
                                if send_email(user['email'], join_email_subject, join_email_body):
                                    st.success(f"An email with the direct join link has been sent to {user['email']}!")
                                else:
                                    st.error(f"Failed to send email to {user['email']}. Please check terminal for SMTP errors or email configuration.")
                                # Display a clickable link regardless of email send status for demo
                                st.markdown(f"**Simulating browser launch:** [Join {event['event_name']}]({event['join_link']})")

                    st.markdown("---")
            else:
                st.info("No upcoming masterclasses currently. Check back soon!")

            st.subheader("Your Personalized Pre-Class Learning Path (AI-Curated):")
            st.markdown(f"""
            Based on your interests (like **{user.get('primary_interest', 'Data Science')}**),
            our AI recommends the following bite-sized content to get you ready for your next masterclass
            or deepen your understanding.
            """)
            st.info("*(Note: In a full product, this content dynamically adapts based on your engagement and understanding.)*")

            # Fixed set of mock content items for the display (Illustrative for prototype)
            mock_learning_path_content_display = [
                {"title": "Deep Dive: Introduction to Data Pipelines", "link": "https://example.com/deep-dive-pipelines", "type": "Video", "duration": "10 min"},
                {"title": "Article: Key Principles of Data Warehousing", "link": "https://example.com/principles-warehousing", "type": "Article", "duration": "7 min read"},
                {"title": "Quiz: Test Your SQL Knowledge (Level 1)", "link": "https://example.com/sql-quiz-level1", "type": "Quiz"},
                {"title": "Pre-flight Check: Ensuring your Environment is Ready", "link": "https://example.com/environment-check", "type": "Checklist", "duration": "3 min"},
            ]

            for content in mock_learning_path_content_display: 
                st.markdown(f"**- [{content['type']}: {content['title']}]({content['link']})** (Approx. {content.get('duration', 'N/A')})")

            if st.session_state.get('last_sent_join_email_content'):
                st.markdown("### Sent 'Join Now' Email Content (for demo purposes):")
                st.code(st.session_state.last_sent_join_email_content, language='html')


        # --- Personalized Reminders Demo (Updated to use DB user data and config data) ---
        elif demo_choice == "Personalized Reminders Demo":
            st.header("1. AI-Driven Personalized Reminders & Value Reinforcement")
            st.markdown("""
            See how our AI generates unique, personalized email and SMS reminders based on *your* profile data
            and an assumed 'Attendance Likelihood'.
            """)

            current_user_db_data = st.session_state.current_user_data
            if current_user_db_data:
                st.markdown(f"---")
                st.write(f"**Generating reminders for you:** {current_user_db_data['name']} ({current_user_db_data['email']})")
                
                # Construct mock user data for prediction function using DB data
                # The prediction function in personalized_reminders.py expects specific fields.
                # Use a template from MOCK_DEMO_USERS for consistent demo outcome of the rule-based AI.
                base_demo_user_template = MOCK_DEMO_USERS[0] 

                mock_user_for_prediction = {
                    'user_id': current_user_db_data['id'],
                    'name': current_user_db_data['name'],
                    'email': current_user_db_data['email'],
                    'registration_timestamp': base_demo_user_template['registration_timestamp'], 
                    'lead_source': base_demo_user_template['lead_source'], 
                    'primary_interest': current_user_db_data['primary_interest'] if current_user_db_data['primary_interest'] else base_demo_user_template['primary_interest'],
                    'professional_background': current_user_db_data['professional_background'] if current_user_db_data['professional_background'] else base_demo_user_template['professional_background'],
                    'city': current_user_db_data.get('city', base_demo_user_template['city']), 
                    'has_attended_past_events': bool(current_user_db_data.get('has_attended_past_events', 0)),
                    'last_login_days_ago': (datetime.now() - datetime.strptime(current_user_db_data['last_login'].split('.')[0], '%Y-%m-%d %H:%M:%S')).days
                }

                likelihood = predict_attendance_likelihood(mock_user_for_prediction)
                st.info(f"**AI Predicted Attendance Likelihood:** {likelihood} (Based on your profile and simulated engagement for demo purposes)")
                
                st.markdown("### Generated Communications:")

                email_content = generate_personalized_reminder(mock_user_for_prediction, likelihood, message_type="email_pre_class")
                st.markdown("#### Email Reminder")
                st.code(email_content, language='text')

                sms_content = generate_personalized_reminder(mock_user_for_prediction, likelihood, message_type="sms_final_push")
                st.markdown("#### SMS Reminder")
                st.code(sms_content, language='text')
            else:
                st.warning("Please log in to see personalized reminders.")


        # --- Chatbot Demo ---
        elif demo_choice == "AI-Powered Chatbot":
            st.header("2. AI-Powered Pre-Class Chatbot")
            st.markdown("""
            Interact with our prototype chatbot designed to answer common pre-masterclass FAQs instantly.
            This demonstrates AI's role in immediate friction removal and providing self-serve support.
            """)

            if not st.session_state.chatbot_messages: 
                 st.session_state.chatbot_messages.append({"role": "assistant", "content": f"Hello {user['name']}! I am the Scaler Masterclass Bot. How can I help you prepare for the {CLASS_DETAILS['name']} today? You can ask about the join link, tech requirements, recording, class time, what the session is about, what you'll learn, or who the instructor is."})

            for message in st.session_state.chatbot_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            if prompt := st.chat_input("Ask me about the Masterclass..."):
                st.session_state.chatbot_messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                response = get_chatbot_response(prompt)
                
                st.session_state.chatbot_messages.append({"role": "assistant", "content": response})
                with st.chat_message("assistant"):
                    st.markdown(response)

        # --- Previous Meeting Summaries Demo ---
        elif demo_choice == "Previous Meeting Summaries":
            st.header("✨ Previous Meeting Insights (AI-Summarized)")
            st.markdown(f"Welcome back, **{user['name']}**! Here you can find AI-generated summaries and insights from past masterclasses you were part of (or that are generally relevant).")
            st.info("This feature showcases how AI can process meeting transcripts to provide actionable takeaways, saving you time and reinforcing learning.")

            past_registrations = db.get_user_registrations(user['id'])
            if past_registrations:
                has_summaries = False
                for reg in past_registrations:
                    event_details = db.get_event_by_id(reg['event_id'])
                    
                    if event_details and event_details['status'] == 'past': 
                        meeting_summary = db.get_meeting_summary(reg['event_id'])
                        if meeting_summary:
                            has_summaries = True
                            st.subheader(f"Summary for: {event_details['event_name']}")
                            st.write(f"**Your Registration Status:** {reg['attendance_status'].replace('_', ' ').title()}")
                            st.write(f"**Summary Generated On:** {meeting_summary['generated_timestamp'].split('.')[0].split(' ')[0]}")

                            st.markdown(f"**Brief Summary:** {meeting_summary['summary_text']}")
                            
                            st.markdown("**Key Learnings:**")
                            for learn in meeting_summary['key_learnings']:
                                st.markdown(f"- {learn}")
                            
                            st.markdown("**Action Items:**")
                            for action in meeting_summary['action_items']:
                                st.markdown(f"- {action}")
                            
                            if meeting_summary['qa_highlights'] and len(meeting_summary['qa_highlights']) > 0:
                                st.markdown("**Q&A Highlights:**")
                                for qa in meeting_summary['qa_highlights']:
                                    st.markdown(f"- **Q:** {qa[0]}")
                                    st.markdown(f"  **A:** {qa[1]}")
                            
                            st.write(f"**Overall Sentiment (AI Score):** {meeting_summary['sentiment_score']:.2f} (closer to 1.0 is more positive)")
                            st.write(f"**Topics Covered (AI Tags):** {', '.join(meeting_summary['topic_tags'])}")
                            
                            st.markdown(f"[View Recording]({meeting_summary['recording_link']})")
                            st.markdown("---")
                if not has_summaries:
                    st.info("No AI summaries available for your past attended/registered events yet.")
            else:
                st.info("You haven't registered for any events yet.")

        # --- Set Custom Reminders ---
        elif demo_choice == "Set Custom Reminders":
            st.header("⏰ Set Your Own Meeting Reminders")
            st.markdown("Want an extra nudge? Set a personalized reminder for any upcoming masterclass!")

            all_user_regs = db.get_user_registrations(user['id'])
            upcoming_regs_with_details = []
            for reg in all_user_regs:
                event_details = db.get_event_by_id(reg['event_id'])
                if event_details and event_details['status'] == 'upcoming':
                    event_dt_str = event_details['event_date'].split('.')[0]
                    try:
                        event_dt_obj = datetime.strptime(event_dt_str, '%Y-%m-%d %H:%M:%S')
                        # Only show events that are truly in the future for setting new reminders
                        if event_dt_obj > datetime.now(): 
                             upcoming_regs_with_details.append(event_details) 
                    except ValueError:
                        continue 

            if not upcoming_regs_with_details:
                st.info("You need to register for an upcoming event first to set a reminder.")
                return

            event_options = {event['event_name']: event for event in upcoming_regs_with_details} 
            selected_event_name = st.selectbox("Select an Upcoming Event:", list(event_options.keys()))

            if selected_event_name:
                selected_event_details = event_options[selected_event_name]
                
                st.markdown(f"**For:** {selected_event_details['event_name']}")
                st.markdown(f"**Original Time:** {selected_event_details['event_date'].split(' ')[0]} at {selected_event_details['event_time']}")

                col_rem1, col_rem2 = st.columns(2)
                with col_rem1:
                    # Default date is today, but min_value should ensure it's not before today
                    reminder_date = st.date_input("Reminder Date", datetime.now().date(), min_value=datetime.now().date(), key="rem_date")
                with col_rem2:
                    # Default time is current time. Streamlit automatically validates combined datetime for past.
                    reminder_time = st.time_input("Reminder Time", datetime.now().time(), key="rem_time")

                if st.button("Set My Reminder"):
                    try:
                        set_dt = datetime.combine(reminder_date, reminder_time)
                        
                        if set_dt <= datetime.now(): # Check if the reminder is set in the past
                            st.error("Reminder time must be in the future.")
                        else:
                            reminder_id = db.set_user_reminder(user['id'], selected_event_details['id'], set_dt)
                            if reminder_id:
                                st.success(f"Reminder set for {selected_event_details['event_name']} on {set_dt.strftime('%Y-%m-%d at %H:%M')}! You will receive an email (or preferred notification) at that time.")
                                
                                # Prepare the actual email content
                                reminder_subject = f"Your Custom Reminder for {selected_event_details['event_name']}"
                                reminder_body_html = f"""
                                <html>
                                    <body>
                                        <p>Hi {user['name']},</p>
                                        <p>This is your personalized reminder for the upcoming <strong>{selected_event_details['event_name']}</strong>.</p>
                                        <p>It's scheduled for <strong>{selected_event_details['event_date'].split(' ')[0]} at {selected_event_details['event_time']}</strong>.</p>
                                        <p>Don't forget to join here: <a href="{selected_event_details['join_link']}" target="_blank">Join the Masterclass!</a></p>
                                        <p>You set this reminder for {set_dt.strftime('%Y-%m-%d at %H:%M')}.</p>
                                        <p>The Scaler Team</p>
                                    </body>
                                </html>
                                """
                                # Send the real email
                                if send_email(user['email'], reminder_subject, reminder_body_html):
                                    st.session_state.last_sent_custom_reminder_content = reminder_body_html
                                    st.success(f"A test email for your custom reminder has been sent to {user['email']}!")
                                else:
                                    # This error would be more specific from communication_manager.py
                                    st.error("Failed to send custom reminder email. Please check your Brevo/SMTP settings or terminal for specific errors.")
                            else:
                                st.error("Failed to set reminder. It might already exist or there was a database error.")
                    except Exception as e:
                        st.error(f"Error setting reminder: {e}")

            user_reminders_for_event = []
            if selected_event_name: 
                user_reminders_for_event = db.get_user_reminders_for_event(user['id'], selected_event_details['id']) 

            if user_reminders_for_event:
                st.markdown("---")
                st.subheader("Your Active Reminders for This Event:")
                for rem in user_reminders_for_event:
                    status_text = rem['status'].replace('_', ' ').title()
                    # Ensure datetime parsing for display
                    rem_dt_obj = datetime.strptime(rem['reminder_datetime'].split('.')[0], '%Y-%m-%d %H:%M:%S')
                    st.write(f"- On {rem_dt_obj.strftime('%Y-%m-%d at %H:%M')}, Status: {status_text}")
            
            if st.session_state.get('last_sent_custom_reminder_content'):
                st.markdown("### Sent Custom Reminder Email Content (for demo purposes):")
                st.code(st.session_state.last_sent_custom_reminder_content, language='html')


    except Exception as e:
        st.error(f"An unexpected error occurred in the main application display. Please try logging out and in, or contact support.")
        st.exception(e) # This will print the full traceback on the app page
        st.warning("Debugging info printed above. You might need to refresh the page.")

# --- Main Application Flow (based on login status) ---
if st.session_state.logged_in:
    show_main_app()
else:
    show_login_signup_page()