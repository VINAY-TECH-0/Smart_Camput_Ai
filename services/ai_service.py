import requests
import logging
import streamlit as st
import config

logger = logging.getLogger("AIService")

class AIService:
    @staticmethod
    def get_api_keys() -> tuple[str, str]:
        """Fetch API keys, preferring session state overrides (from settings UI) over config defaults."""
        google_key = st.session_state.get("override_google_api_key", "").strip() or config.GOOGLE_API_KEY
        openai_key = st.session_state.get("override_openai_api_key", "").strip() or config.OPENAI_API_KEY
        return google_key, openai_key

    @staticmethod
    def get_active_provider() -> str:
        """Determines active provider. If settings model choice exists, use it; otherwise fallback to key availability."""
        google_key, openai_key = AIService.get_api_keys()
        
        pref = st.session_state.get("ai_provider_preference", "gemini")
        if pref == "gemini" and google_key:
            return "gemini"
        elif pref == "openai" and openai_key:
            return "openai"
            
        # Dynamic fallback
        if google_key:
            return "gemini"
        elif openai_key:
            return "openai"
        return "none"

    @staticmethod
    def call_gemini(prompt: str, api_key: str) -> str:
        """Call the Google Gemini API using direct requests."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "topP": 0.95,
                "maxOutputTokens": 2048
            }
        }
        
        try:
            logger.info("Calling Gemini API...")
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            res_json = response.json()
            
            # Extract content text
            text = res_json['candidates'][0]['content']['parts'][0]['text']
            return text
        except Exception as e:
            logger.error(f"Gemini API failure: {e}")
            # If JSON parsing or HTTP failed, retrieve error details if available
            try:
                err_detail = response.json().get("error", {}).get("message", str(e))
            except:
                err_detail = str(e)
            return f"❌ Gemini API Error: {err_detail}"

    @staticmethod
    def call_openai(prompt: str, api_key: str) -> str:
        """Call the OpenAI API using direct requests."""
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "You are a helpful, brilliant smart campus virtual assistant."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        try:
            logger.info("Calling OpenAI API...")
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            res_json = response.json()
            
            # Extract content text
            text = res_json['choices'][0]['message']['content']
            return text
        except Exception as e:
            logger.error(f"OpenAI API failure: {e}")
            try:
                err_detail = response.json().get("error", {}).get("message", str(e))
            except:
                err_detail = str(e)
            return f"❌ OpenAI API Error: {err_detail}"

    @classmethod
    def generate_response(cls, prompt: str, system_context: str = "") -> str:
        """Generate response from active provider (Gemini or OpenAI)."""
        google_key, openai_key = cls.get_api_keys()
        provider = cls.get_active_provider()
        
        full_prompt = prompt
        if system_context:
            full_prompt = f"{system_context}\n\nUser Question:\n{prompt}"
            
        if provider == "gemini":
            return cls.call_gemini(full_prompt, google_key)
        elif provider == "openai":
            return cls.call_openai(full_prompt, openai_key)
        else:
            return (
                "⚠️ **No Active AI Provider Configured**\n\n"
                "Please configure either a Google API Key or an OpenAI API Key in the **Settings** page or "
                "set them in your project's `.env` file to enable the AI assistant."
            )

    # --- Pre-tuned Campus Assistance Contexts ---
    @classmethod
    def ask_campus_qa(cls, query: str) -> str:
        context = (
            "You are the official Smart Campus Virtual Assistant. Your goal is to answer campus life, administrative, "
            "and structural questions. Offer friendly, informative guidance about university hostels, library timings (8 AM - 10 PM), "
            "mess schedules, clubs, sports facilities, and course registration procedures. If you don't know something, "
            "answer based on typical university guidelines, but remind the user to check with the administration office."
        )
        return cls.generate_response(query, context)

    @classmethod
    def student_helper(cls, homework_query: str) -> str:
        context = (
            "You are a brilliant academic coach and student helper. Explain concepts clearly, break down hard problems "
            "step-by-step, suggest reference books, write sample coding code or math expressions where helpful, and encourage "
            "critical thinking. Never just give raw answers, explain the 'why' behind them."
        )
        return cls.generate_response(homework_query, context)

    @classmethod
    def faculty_helper(cls, task_query: str) -> str:
        context = (
            "You are an executive assistant for university professors and faculty. Assist in designing syllabus templates, "
            "creating exam grading rubrics, summarizing recent academic research papers, writing formal letters or student notices, "
            "and drafting administrative email templates. Maintain a highly professional and scholarly tone."
        )
        return cls.generate_response(task_query, context)

    @classmethod
    def summarize_document(cls, document_text: str) -> str:
        prompt = (
            f"Please read the following document and provide:\n"
            f"1. A concise 3-sentence summary.\n"
            f"2. A bulleted list of the key takeaways/important concepts.\n"
            f"3. Any actionable next steps or dates mentioned.\n\n"
            f"Document Text:\n{document_text}"
        )
        return cls.generate_response(prompt)

    @classmethod
    def suggest_timetable(cls, inputs_text: str) -> str:
        prompt = (
            f"Design a highly optimized, personalized weekly study/lesson timetable based on these details:\n"
            f"{inputs_text}\n\n"
            f"Please format it as a markdown table showing Days (Monday to Friday) and timeslots (e.g. Morning, Mid-day, Afternoon). "
            f"Include study breaks, revision periods, and productivity tips to avoid burnout."
        )
        return cls.generate_response(prompt)
