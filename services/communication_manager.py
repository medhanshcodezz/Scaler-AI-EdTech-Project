# services/communication_manager.py

import os

# These variables are kept for conceptual understanding, but they are not used for real sending in this simulation mode.
# For a real system, these would be populated via secure environment variables and used for live SMTP.
EMAIL_FROM_DISPLAY_ADDRESS = 'simulated_sender@scaler.com' # This will appear in simulation logs
SMTP_LOGIN_USERNAME = 'simulated_login@smtp-brevo.com'
SMTP_LOGIN_PASSWORD = 'simulated_password'
SMTP_SERVER = 'simulated.smtp.com'
SMTP_PORT = 587

def send_email(to_email, subject, body_html):
    """
    Simulates sending an email by printing its content.
    Returns True always for demo purposes to ensure success flow in the Streamlit app.
    In a production system, this function would handle actual SMTP or API calls securely.
    """
    print("\n" + "="*80)
    print("               *** EMAIL SENDING SIMULATION ***               ")
    print(" (Real email delivery configured separately, but not required for prototype demo) ")
    print("="*80)
    print(f"SIMULATED EMAIL FROM: {EMAIL_FROM_DISPLAY_ADDRESS}")
    print(f"SIMULATED EMAIL TO: {to_email}")
    print(f"SUBJECT: {subject}")
    print(f"--- EMAIL BODY (HTML) ---")
    print(body_html)
    print("="*80)
    print(f"Simulated: Email content for '{subject}' prepared for {to_email}")
    print("="*80 + "\n")
    
    # Crucial for the demo: always return True so the Streamlit app's UI shows success
    return True 

# --- Example Usage / Test ---
if __name__ == "__main__":
    print("--- Testing Simulated Email Communication Manager ---")
    
    test_recipient = "test_user@example.com" 
    test_subject = "Test Email from Scaler AI Prototype (SIMULATED)"
    test_body_html = """
    <html>
        <body>
            <p>Hi there,</p>
            <p>This is a <strong>simulated test email</strong> from your Scaler AI prototype app. <br>
            It shows how real emails would look if configuration was live.</p>
            <p>Best regards,</p>
            <p>The Scaler Team</p>
        </body>
    </html>
    """
    
    print(f"Attempting to simulate sending test email to {test_recipient}...")
    if send_email(test_recipient, test_subject, test_body_html):
        print(f"Test email simulation successful for {test_recipient}!")
    else:
        print(f"Test email simulation failed for {test_recipient}. (This path should not be reached)")