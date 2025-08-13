# src/personalized_reminders.py

import datetime
from config import CLASS_DETAILS, CLASS_DATETIME, PRE_CLASS_CONTENT, SOCIAL_PROOF_DATA, MOCK_DEMO_USERS

# --- AI Logic 1: Predict Attendance Likelihood (Enhanced Rule-Based for Prototype) ---
# Note: This function is designed to work with user data dictionaries.
# When called from app.py, actual DB user data is mapped to this format for prediction.
def predict_attendance_likelihood(user_data):
    likelihood_score = 50 # Base score

    # Calculate days between user's registration and the class date
    # Use CLASS_DATETIME from config for consistency
    days_registered_before_class = (CLASS_DATETIME - user_data['registration_timestamp']).days

    # Rule 1: Registration time relative to class date
    if days_registered_before_class >= 7: # Registered more than a week ago (early commitment)
        likelihood_score += 20
    elif days_registered_before_class >= 3: # Mid-range registration
        likelihood_score += 10
    elif days_registered_before_class < 2: # Registered very recently (could be impulsive/forgotten quickly)
        likelihood_score -= 10
    
    # Rule 2: Lead Source strength (simulated)
    if user_data['lead_source'] == 'Direct Search' or user_data['lead_source'] == 'Referral':
        likelihood_score += 15
    elif user_data['lead_source'] == 'Facebook Ad':
        likelihood_score -= 5
    elif user_data['lead_source'] == 'LinkedIn Ad':
        likelihood_score += 5 

    # Rule 3: Past Attendance history
    if user_data['has_attended_past_events']:
        likelihood_score += 10
    else:
        likelihood_score -= 5
    
    # Rule 4: Recent login/engagement (simulated)
    if user_data.get('last_login_days_ago') is not None and user_data['last_login_days_ago'] < 5: # Logged in recently, indicates higher engagement
        likelihood_score += 10
    elif user_data.get('last_login_days_ago') is not None and user_data['last_login_days_ago'] > 10: # Not logged in recently, lower engagement
        likelihood_score -= 5
    elif user_data.get('last_login_days_ago') is None: # If no last login info, neutral impact
        pass

    # Rule 5: Professional background/role (simulated high-value roles tend to be more committed)
    if user_data.get('professional_background') in ['Senior Data Engineer', 'Consultant']:
        likelihood_score += 5

    # Ensure score is within a range of 0-100
    likelihood_score = max(0, min(100, likelihood_score))

    if likelihood_score >= 80:
        return "High"
    elif likelihood_score >= 55: 
        return "Medium"
    else:
        return "Low"

# --- AI Logic 2: Generate Personalized Reminders ---
# Note: This function also works with user_data structured as expected by this module.
def generate_personalized_reminder(user_data, likelihood, message_type="email_pre_class"):
    name = user_data['name']
    class_name = CLASS_DETAILS['name']
    class_date = CLASS_DETAILS['date_str']
    class_time = CLASS_DETAILS['time_str']
    join_link = CLASS_DETAILS['join_link']
    instructor = CLASS_DETAILS['instructor_name']

    # Dynamic Social Proof Integration
    social_proof_text = ""
    # Prioritize professional background, then interest, then city for social proof
    if user_data.get('professional_background') in SOCIAL_PROOF_DATA and SOCIAL_PROOF_DATA[user_data['professional_background']] > 1:
        count = SOCIAL_PROOF_DATA[user_data['professional_background']]
        social_proof_text = f"Over {count} of your peers in {user_data['professional_background']} roles have registered!"
    elif user_data.get('primary_interest') in SOCIAL_PROOF_DATA and SOCIAL_PROOF_DATA[user_data['primary_interest']] > 1:
         count = SOCIAL_PROOF_DATA[user_data['primary_interest']]
         social_proof_text = f"Many ({count}) others interested in {user_data['primary_interest']} are also attending!"
    elif user_data.get('city') in SOCIAL_PROOF_DATA and SOCIAL_PROOF_DATA[user_data['city']] > 1:
        count = SOCIAL_PROOF_DATA[user_data['city']]
        social_proof_text = f"More than {count} people from {user_data['city']} are joining!"
    else:
        # Fallback general social proof if specific isn't available
        social_proof_text = "Hundreds of enthusiastic learners have already registered!"


    # Personalized Call to Action / Value Reinforcement based on likelihood and interest
    personalized_nudge = ""
    recommended_content_html = "" # Changed to html string

    # AI-Driven Pre-Class Content Recommendation
    # Try to find content specific to user's primary_interest, fallback to 'Other' if not found
    content_item = PRE_CLASS_CONTENT.get(user_data.get('primary_interest'), PRE_CLASS_CONTENT['Other'])
    
    if content_item:
        recommended_content_html = f"""
        <p><b>Quick tip:</b> To get even more from the masterclass, check out this 
        <a href="{content_item['link']}" target="_blank">{content_item['type']} on '{content_item['title']}'</a> 
        (Approx. {content_item['duration']}).</p>
        """
        if likelihood == "Low": # Stronger nudge for low likelihood
            recommended_content_html = f"""
            <p><b>Boost your learning!</b> A quick 
            <a href="{content_item['link']}" target="_blank">{content_item['type']} on '{content_item['title']}'</a> 
            (Approx. {content_item['duration']}) could make a big difference for your masterclass prep.</p>
            """
    

    if likelihood == "High":
        personalized_nudge = f"Get ready to deep-dive into {user_data['primary_interest']} and learn from {instructor}. This class is perfect for you to solidify your skills!"
    elif likelihood == "Medium":
        personalized_nudge = f"Don't miss out on mastering {CLASS_DETAILS['key_takeaways'][0]}! This is a unique opportunity to learn directly from {instructor} and network with peers. {social_proof_text}"
    else: # Low likelihood - urgent, benefit-driven, FOMO, direct action
        personalized_nudge = f"🚨 <b>Act Now, {name}!</b> This {class_name} is your direct path to mastering {CLASS_DETAILS['key_takeaways'][1]}. {social_proof_text} Don't miss out on these critical insights and the live Q&A with {instructor}!"
        
    
    # HTML formatted email body
    if message_type == "email_pre_class":
        subject_line = f"Reminder: Your {class_name} is This Saturday!"
        if likelihood == "Low":
            subject_line = f"⭐ Urgent: Don't Miss Out on Your {class_name}, {name}! Your Career Awaits!"
        elif likelihood == "Medium":
            subject_line = f"Your {class_name} is Happening Soon! A Quick Prep Tip for {name}"


        email_body_html = f"""
<html>
    <body>
        <p>Hi {name},</p>
        <p>Just a friendly reminder that your upcoming <b>{class_name}</b> with <b>{instructor}</b> is happening on <b>{class_date} at {class_time}</b>.</p>

        <p>{personalized_nudge}</p>
        {recommended_content_html}

        <p>Here are some quick highlights of what you'll gain:</p>
        <ul>
            <li>{CLASS_DETAILS['key_takeaways'][0]}</li>
            <li>{CLASS_DETAILS['key_takeaways'][1]}</li>
            <li>{CLASS_DETAILS['key_takeaways'][2]}</li>
        </ul>

        <p>Join the class here: <a href="{join_link}" target="_blank">Join the Masterclass</a></p>

        <p>We're excited to see you there!</p>
        <p>The Scaler Team</p>
    </body>
</html>
"""
        return email_body_html

    elif message_type == "sms_final_push":
        # SMS is plain text, keep it concise and direct
        base_sms = f"Hi {name}, your {class_name} starts at {class_time} today! Join now: {join_link}"
        if likelihood == "Low":
            final_sms_body = f"Last chance, {name}! Your {class_name} is LIVE at {class_time}. Don't miss expert insights + {social_proof_text}! Join: {join_link}"
        else:
            final_sms_body = base_sms + (f" {personalized_nudge.split('!')[0].split('.')[0]}." if "!" in personalized_nudge or "." in personalized_nudge else "") 
            if recommended_content_html: # Add a shortened tip for SMS if content is recommended
                content_title_short = content_item['title'].split(':')[0] # Just grab first part of title
                final_sms_body += f" Tip: Check out '{content_title_short}'! {content_item['link']}"


        return final_sms_body

# --- Main execution loop (for direct script testing - less used now in Streamlit app) ---
if __name__ == "__main__":
    print("--- Simulating AI-Driven Personalized Reminders (Enhanced) ---")

    # Use MOCK_DEMO_USERS directly as this script's own test data
    for user_data in MOCK_DEMO_USERS:
        print(f"\nProcessing user: {user_data['name']} ({user_data['user_id']})")

        likelihood = predict_attendance_likelihood(user_data)
        print(f"  AI Predicted Attendance Likelihood: {likelihood}")
        
        print("\n  --- Personalized Pre-Class Email (HTML) ---")
        email_content = generate_personalized_reminder(user_data, likelihood, message_type="email_pre_class")
        print(email_content) # This will print raw HTML to terminal

        print("\n  --- Personalized Final SMS Reminder ---")
        sms_content = generate_personalized_reminder(user_data, likelihood, message_type="sms_final_push")
        print(sms_content)

        print("\n" + "="*50)