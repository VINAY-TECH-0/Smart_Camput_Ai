import streamlit as st
import uuid
from datetime import datetime
from database import get_db
from services.ai_service import AIService
from services.database_service import DatabaseService
from components.navbar import render_navbar
import utils

logger = utils.get_logger("AI_AssistantUI")

def show_ai_assistant():
    render_navbar("AI Campus Co-Pilot")
    
    db = next(get_db())
    user_id = st.session_state.get("auth_user_id")
    
    # 1. Initialize session variables for Chat
    if "chat_session_id" not in st.session_state:
        st.session_state.chat_session_id = str(uuid.uuid4())
    if "ai_category" not in st.session_state:
        st.session_state.ai_category = "Campus Q&A"
        
    # --- Sidebar/Left Controls Card ---
    col_menu, col_chat = st.columns([1, 2])
    
    with col_menu:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>Assistant Console</h3>", unsafe_allow_html=True)
        
        # Category Selector
        categories = ["Campus Q&A", "Student Homework Help", "Faculty Assistant", "Document Summarizer", "Timetable Suggestion"]
        selected_cat = st.selectbox("AI Skill Mode", categories, index=categories.index(st.session_state.ai_category))
        
        if selected_cat != st.session_state.ai_category:
            st.session_state.ai_category = selected_cat
            # Reset session ID when swapping modes to avoid text mixups
            st.session_state.chat_session_id = str(uuid.uuid4())
            st.rerun()
            
        st.markdown("---")
        
        # Provider Preference Settings
        google_key, openai_key = AIService.get_api_keys()
        
        st.markdown("**LLM Engine Config**")
        provider_pref = st.radio(
            "Model Preference",
            ["Gemini (Flash)", "OpenAI (GPT-4o)"],
            index=0 if st.session_state.get("ai_provider_preference") != "openai" else 1,
            key="ai_pref_radio"
        )
        # Update preference in session
        st.session_state.ai_provider_preference = "openai" if "OpenAI" in provider_pref else "gemini"
        
        # Display key status indicator badges
        gemini_status = "✅ Connected" if google_key else "❌ Missing Key"
        openai_status = "✅ Connected" if openai_key else "❌ Missing Key"
        
        st.markdown(
            f"""
            <div style="font-size:0.8rem; line-height:1.6; color:#94a3b8;">
                Gemini API: <strong style="color: {'#10b981' if google_key else '#ef4444'};">{gemini_status}</strong><br/>
                OpenAI API: <strong style="color: {'#10b981' if openai_key else '#ef4444'};">{openai_status}</strong>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        # Session controls
        st.markdown("---")
        st.markdown("**History Sessions**")
        
        # Retrieve previous sessions
        sessions = DatabaseService.get_chat_sessions(db, user_id)
        if sessions:
            # Sort sessions, put active first
            if st.session_state.chat_session_id not in sessions:
                sessions.insert(0, st.session_state.chat_session_id)
            
            selected_sess = st.selectbox(
                "Select Chat Log",
                sessions,
                index=sessions.index(st.session_state.chat_session_id),
                format_func=lambda x: f"Log: {x[:8]}..."
            )
            if selected_sess != st.session_state.chat_session_id:
                st.session_state.chat_session_id = selected_sess
                st.rerun()
        else:
            st.markdown("<small style='color:#64748b;'>No saved chats found.</small>", unsafe_allow_html=True)
            
        if st.button("🗑️ Reset Chat Console", use_container_width=True):
            st.session_state.chat_session_id = str(uuid.uuid4())
            st.rerun()
            
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Right Chat Box / Panel ---
    with col_chat:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f"<h3 style='margin-top:0; color:#f8fafc; font-weight:700;'>🤖 {st.session_state.ai_category}</h3>", unsafe_allow_html=True)
        
        # Retrieve chat history for the active session
        chat_history = DatabaseService.get_chat_history(db, user_id, st.session_state.chat_session_id)
        
        # Create a container for messages to manage heights/scroll
        message_container = st.container()
        
        with message_container:
            # Print initial greeting if new session
            if not chat_history:
                welcome_msgs = {
                    "Campus Q&A": "Hello! I am your Smart Campus virtual guide. Ask me anything about class schedules, library hours, clubs, hostels, or registration details!",
                    "Student Homework Help": "Hi there! Ready to study? Share any concepts, code files, or math exercises you are working on, and I'll walk you through them step-by-step.",
                    "Faculty Assistant": "Welcome, Professor. I can outline lesson plans, design rubrics, or compile summary outlines of scientific articles. What can I do for you today?",
                    "Document Summarizer": "Please copy and paste your document text below or upload details, and I will compile structured takeaways for you.",
                    "Timetable Suggestion": "Provide your study items, class hours, and revision needs, and I'll structure a custom weekly schedule in a clean markdown table!"
                }
                st.markdown(
                    f'<div class="chat-bubble-assistant">{welcome_msgs.get(st.session_state.ai_category)}</div>', 
                    unsafe_allow_html=True
                )
            else:
                for msg in chat_history:
                    bubble_class = "chat-bubble-user" if msg.role == "user" else "chat-bubble-assistant"
                    st.markdown(f'<div class="{bubble_class}">{msg.message}</div>', unsafe_allow_html=True)
        
        # Clear float bugs
        st.markdown("<div style='clear: both;'></div>", unsafe_allow_html=True)
        
        # Specific UI helper fields for Document Summarizer & Timetables
        if st.session_state.ai_category == "Document Summarizer":
            st.markdown("<br/>", unsafe_allow_html=True)
            doc_input = st.text_area("Paste document text here to summarize:", height=150, placeholder="Type or paste long document context...")
            if st.button("📝 Summarize Document", use_container_width=True):
                if doc_input.strip():
                    # Save user message
                    DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "user", f"[DOCUMENT SUMMARIZATION ATTEMPT] - Text length: {len(doc_input)} characters")
                    
                    with st.spinner("Processing document summary..."):
                        summary = AIService.summarize_document(doc_input)
                    
                    # Save AI message
                    DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "assistant", summary)
                    st.rerun()
                else:
                    st.warning("Please paste some text first.")
                    
        elif st.session_state.ai_category == "Timetable Suggestion":
            st.markdown("<br/>", unsafe_allow_html=True)
            with st.form("timetable_inputs_form"):
                study_subjects = st.text_input("Syllabus / Subjects to include", placeholder="e.g. Data Structures, Digital Logic, Linear Algebra")
                available_hours = st.slider("Daily study hours budget", min_value=1, max_value=12, value=4)
                breaks_freq = st.selectbox("Preferred breaks interval", ["Every 45 mins (Pomodoro)", "Every 90 mins", "One long break in the middle"])
                
                generate_tt = st.form_submit_button("📅 Generate Study Timetable")
                
                if generate_tt:
                    inputs_text = f"Subjects: {study_subjects}\nDaily Budget: {available_hours} hours\nBreaks: {breaks_freq}"
                    DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "user", f"Generate Timetable request:\n{inputs_text}")
                    
                    with st.spinner("Structuring study schedule..."):
                        timetable = AIService.suggest_timetable(inputs_text)
                        
                    DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "assistant", timetable)
                    st.rerun()
                    
        else:
            # Standard Chat Input for Q&A and helpers
            user_input = st.chat_input("Type your message here...")
            if user_input:
                # Save user message
                DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "user", user_input)
                
                # Fetch AI response
                with st.spinner("Assistant is typing..."):
                    if st.session_state.ai_category == "Campus Q&A":
                        ai_response = AIService.ask_campus_qa(user_input)
                    elif st.session_state.ai_category == "Student Homework Help":
                        ai_response = utils.student_helper(user_input) if hasattr(utils, "student_helper") else AIService.student_helper(user_input)
                    elif st.session_state.ai_category == "Faculty Assistant":
                        ai_response = AIService.faculty_helper(user_input)
                    else:
                        ai_response = AIService.generate_response(user_input)
                        
                # Save assistant response
                DatabaseService.save_chat_message(db, user_id, st.session_state.chat_session_id, "assistant", ai_response)
                
                # Log usage activity
                DatabaseService.log_activity(db, user_id, "AI Usage", f"Used AI Assistant category: {st.session_state.ai_category}")
                st.rerun()
                
        st.markdown('</div>', unsafe_allow_html=True)
        
    db.close()
