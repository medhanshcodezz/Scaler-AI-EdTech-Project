# src/chatbot_prototype.py

from config import CLASS_DETAILS # Import from config.py

def get_chatbot_response(user_input):
    """
    A simple rule-based chatbot to answer pre-class FAQs.
    This demonstrates the concept of automated FAQ handling.
    In a real-world scenario, this would use more advanced NLP/AI tools.
    """
    user_input_lower = user_input.lower()

    # --- Intent 1: Class Join Link ---
    if any(keyword in user_input_lower for keyword in ["join", "link", "access", "webinar", "meeting"]):
        return f"You can join the {CLASS_DETAILS['name']} directly using this link: {CLASS_DETAILS['join_link']}. See you there!"

    # --- Intent 2: Technical Requirements ---
    elif any(keyword in user_input_lower for keyword in ["tech", "software", "install", "equipment", "device"]):
        return "You'll just need a stable internet connection and a device (laptop/desktop/mobile) to join. No specific software installations are required for attending the live class."

    # --- Intent 3: Recording Availability ---
    elif any(keyword in user_input_lower for keyword in ["record", "recording", "miss", "watch later", "replay"]):
        return "Yes, a recording of the Data Engineering Masterclass will be available to all registered attendees shortly after the live session. We'll send it to your registered email."

    # --- Intent 4: Class Date/Time ---
    elif any(keyword in user_input_lower for keyword in ["when", "date", "time", "starts"]):
        return f"The {CLASS_DETAILS['name']} is happening on {CLASS_DETAILS['date_str']} at {CLASS_DETAILS['time_str']}."

    # --- NEW Intent 5: Session Topic/About ---
    elif any(keyword in user_input_lower for keyword in ["what is it about", "session topic", "masterclass about", "tell me about the class", "course overview"]):
        return f"The {CLASS_DETAILS['name']} is focused on helping you master key concepts in data engineering, from distributed processing to building scalable pipelines. It's designed to give you a solid foundation."

    # --- NEW Intent 6: Outcome/Vision (Key Takeaways) ---
    elif any(keyword in user_input_lower for keyword in ["outcome", "vision", "learn", "gain", "benefits", "what will i get"]):
        takeaways_list = "\n- ".join(CLASS_DETAILS['key_takeaways'])
        return f"By attending the {CLASS_DETAILS['name']}, you will:\n- {takeaways_list}\nThese are practical skills for real-world industry case studies."

    # --- NEW Intent 7: Faculty/Instructor ---
    elif any(keyword in user_input_lower for keyword in ["faculty", "instructor", "who is teaching", "who is the speaker"]):
        return f"The Data Engineering Masterclass will be led by the expert, {CLASS_DETAILS['instructor_name']}. They bring extensive industry experience."

    # --- Generic Greetings/Farewells ---
    elif any(keyword in user_input_lower for keyword in ["hi", "hello", "hey"]):
        return "Hello! I am the Scaler Masterclass Bot. How can I help you with the Data Engineering Masterclass today?"
    elif any(keyword in user_input_lower for keyword in ["bye", "goodbye", "thanks", "thank you"]):
        return "You're welcome! If you have more questions, feel free to ask. See you at the Masterclass!"

    # --- Default/Fallback Response ---
    else:
        return "I'm sorry, I can only answer questions about the Data Engineering Masterclass. Please ask about the join link, tech requirements, recording, class time, what the session is about, what you'll learn, or who the instructor is."

# --- Main Chatbot Interaction Loop (for direct script testing) ---
if __name__ == "__main__":
    print("--- Scaler Masterclass Chatbot Prototype ---")
    print("Type your questions about the Data Engineering Masterclass. Type 'bye' to exit.")
    
    while True:
        user_question = input("\nYou: ")
        if user_question.lower() in ["bye", "exit", "quit"]:
            print("Chatbot: Goodbye! See you at the Masterclass.")
            break
        
        response = get_chatbot_response(user_question)
        print(f"Chatbot: {response}")